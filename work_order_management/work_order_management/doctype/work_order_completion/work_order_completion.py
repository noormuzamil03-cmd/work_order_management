import json

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, cint, flt, get_datetime, now_datetime, nowdate, nowtime, time_diff_in_hours

CONFIRMING = "Pending Confirmation"

# Workflow stage -> status shown on the Work Order Slip
SLIP_STATUS = {
    "Draft": "In Progress",
    CONFIRMING: CONFIRMING,
    "Pending Approval": "Pending Approval",
    "Rework Required": "Rework Required",
    "Approved": "Completed",
}


class WorkOrderCompletion(Document):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from frappe.types import DF
        from work_order_management.work_order_management.doctype.work_order_completion_employee.work_order_completion_employee import WorkOrderCompletionEmployee
        from work_order_management.work_order_management.doctype.work_order_completion_part.work_order_completion_part import WorkOrderCompletionPart

        amended_from: DF.Link | None
        approved_by: DF.Link | None
        approval_wait_hours: DF.Float
        approved_on: DF.Datetime | None
        approver_remarks: DF.SmallText | None
        asset: DF.Data | None
        assigned_department: DF.Link | None
        complaint_type: DF.Literal["", "New", "Repeated"]
        completed_by: DF.Link | None
        completed_by_employees: DF.TableMultiSelect[WorkOrderCompletionEmployee]
        completion_date: DF.Date | None
        completion_time: DF.Time | None
        confirm_users: DF.SmallText | None
        confirmation_since: DF.Datetime | None
        confirmation_wait_hours: DF.Float
        confirmed_by: DF.Link | None
        confirmed_on: DF.Datetime | None
        defect_description: DF.SmallText | None
        details_of_defects: DF.Text
        downtime_hours: DF.Float
        machine_name: DF.Data | None
        parts: DF.Table[WorkOrderCompletionPart]
        pending_since: DF.Datetime | None
        priority: DF.Data | None
        received_by: DF.Link | None
        received_by_card: DF.Data | None
        received_by_employee: DF.Link | None
        received_by_name: DF.Data | None
        reference_no: DF.Data | None
        remarks: DF.SmallText | None
        requester_remarks: DF.SmallText | None
        requesting_department: DF.Link | None
        returned_count: DF.Int
        rework_count: DF.Int
        shift: DF.Link | None
        slip_date: DF.Date | None
        slip_time: DF.Time | None
        stage_log: DF.LongText | None
        total_hours: DF.Float
        work_order_slip: DF.Link
        work_status: DF.Literal["Pending", "Completed"]
        workflow_state: DF.Link | None
    # end: auto-generated types

    def validate(self):
        slip = frappe.db.get_value(
            "Work Order Slip", self.work_order_slip, ["docstatus", "date", "time"], as_dict=True
        )
        if not slip or slip.docstatus != 1:
            frappe.throw(_("Work Order Slip {0} must be submitted.").format(self.work_order_slip))

        # Only one active Completion per Slip
        other = frappe.db.get_value("Work Order Completion", {
            "work_order_slip": self.work_order_slip,
            "docstatus": ["!=", 2],
            "name": ["!=", self.name],
        })
        if other:
            frappe.throw(_("A Work Order Completion ({0}) already exists for this slip.").format(other))

        # ---- Time tracking per stage (see track_stage_times) ----
        self.track_stage_times(slip)

        # Never leave completion date/time empty
        if not self.completion_date or not self.completion_time:
            current = now_datetime()
            self.completion_date = self.completion_date or current.strftime("%Y-%m-%d")
            self.completion_time = self.completion_time or current.strftime("%H:%M:%S")

        if self.workflow_state in (CONFIRMING, "Pending Approval"):
            self.validate_ready_for_approval()
        if self.workflow_state == "Pending Approval":
            self.suggest_complaint_type()

        if self.workflow_state == "Rework Required":
            sent_back_by = self.sent_back_from()
            if sent_back_by == CONFIRMING and not (self.requester_remarks or "").strip():
                frappe.throw(_("Please enter Requester Remarks explaining why the work is not satisfactory."))
            if sent_back_by != CONFIRMING and not self.approver_remarks:
                frappe.throw(_("Please enter Approver Remarks explaining what needs to be reworked."))

        if self.work_status == "Completed":
            self.completion_date = self.completion_date or nowdate()
            self.completion_time = self.completion_time or nowtime()

        if not self.workflow_state:
            # No workflow (old records / direct save): plain slip -> completion time
            self.downtime_hours = self.get_downtime(slip)

    def sent_back_from(self):
        """State the form was in before it came to 'Rework Required' (this save or an earlier one)."""
        before = self.get_doc_before_save()
        prev_state = before.workflow_state if before else None
        if prev_state and prev_state != "Rework Required":
            return prev_state
        try:
            log = json.loads(self.stage_log or "[]")
        except Exception:
            log = []
        last = next((e.get("event") for e in reversed(log) if e.get("event") in ("rework", "returned")), None)
        return CONFIRMING if last == "returned" else "Pending Approval"

    # ------------------------------------------------------------------
    # Stage times
    #   Repair time (downtime_hours) : slip -> work done (sent to the requesting department),
    #                                  minus earlier confirmation and approval waits (rework rounds)
    #   Confirmation wait           : every "Pending Confirmation" period, summed (requesting department)
    #   Approval wait               : every "Pending Approval" period, summed (approver)
    #   Total                       : slip -> approved
    # Neither the requester's nor the approver's delay is counted against the repairing department.
    # ------------------------------------------------------------------
    def track_stage_times(self, slip):
        before = self.get_doc_before_save()
        prev_state = before.workflow_state if before else None
        state = self.workflow_state
        current = now_datetime()

        # Leaving "Pending Confirmation" (Confirm Work Done or Not Satisfied): close the requester's wait
        if prev_state == CONFIRMING and state != CONFIRMING:
            waited = self.close_confirmation_wait(current)
            if state == "Pending Approval":
                self.confirmed_by = frappe.session.user
                self.confirmed_on = current
                self.log_stage("confirmed", current, waited=waited, remarks=(self.requester_remarks or "").strip())
            elif state == "Rework Required":
                self.returned_count = cint(self.returned_count) + 1
                self.log_stage("returned", current, waited=waited, remarks=(self.requester_remarks or "").strip())

        # Entering "Pending Confirmation": work is done now, the requesting department checks it
        if state == CONFIRMING and prev_state != CONFIRMING:
            self.completion_date = current.strftime("%Y-%m-%d")
            self.completion_time = current.strftime("%H:%M:%S")
            self.confirmation_since = current
            from work_order_management.requester_confirmation import confirm_users_for

            self.confirm_users = json.dumps(confirm_users_for(self))
            self.confirmed_by = None
            self.confirmed_on = None
            self.requester_remarks = None
            repair = (time_diff_in_hours(current, self.slip_datetime(slip))
                      - flt(self.approval_wait_hours) - flt(self.confirmation_wait_hours))
            if repair < 0:
                frappe.throw(_("Completion Date/Time cannot be before the Slip Date/Time."))
            self.downtime_hours = round(repair, 2)
            self.log_stage("sent", current, repair=self.downtime_hours, to="requester")

        # Leaving "Pending Approval" (Approve or Send Back for Rework): close the waiting period
        if prev_state == "Pending Approval" and state != "Pending Approval":
            waited = self.close_approval_wait(current)
            if state == "Rework Required":
                self.rework_count = cint(self.rework_count) + 1
                self.log_stage("rework", current, waited=waited, remarks=self.approver_remarks)
            elif state == "Approved":
                self.log_stage("approved", current, waited=waited)

        # Entering "Pending Approval" after the requesting department confirmed: approval wait starts
        if state == "Pending Approval" and prev_state == CONFIRMING:
            self.pending_since = current

        # Entering "Pending Approval" directly (older flow): work is done now
        elif state == "Pending Approval" and prev_state != "Pending Approval":
            self.completion_date = current.strftime("%Y-%m-%d")
            self.completion_time = current.strftime("%H:%M:%S")
            self.pending_since = current
            repair = (time_diff_in_hours(current, self.slip_datetime(slip))
                      - flt(self.approval_wait_hours) - flt(self.confirmation_wait_hours))
            if repair < 0:
                frappe.throw(_("Completion Date/Time cannot be before the Slip Date/Time."))
            self.downtime_hours = round(repair, 2)
            self.log_stage("sent", current, repair=self.downtime_hours)

    def close_confirmation_wait(self, current):
        """Close the running 'Pending Confirmation' period; returns hours waited in this round."""
        waited = 0
        if self.confirmation_since:
            waited = max(time_diff_in_hours(current, get_datetime(self.confirmation_since)), 0)
            self.confirmation_wait_hours = round(flt(self.confirmation_wait_hours) + waited, 2)
        self.confirmation_since = None
        return round(waited, 2)

    def close_approval_wait(self, current):
        """Close the running 'Pending Approval' period; returns hours waited in this round."""
        waited = 0
        since = self.pending_since
        if not since and self.completion_date:
            # Records sent for approval before this tracking existed
            since = get_datetime(f"{self.completion_date} {self.completion_time or '00:00:00'}")
        if since:
            waited = max(time_diff_in_hours(current, get_datetime(since)), 0)
            self.approval_wait_hours = round(flt(self.approval_wait_hours) + waited, 2)
        self.pending_since = None
        return round(waited, 2)

    def log_stage(self, event, at, **extra):
        """Timeline for the form: sent / confirmed / returned / rework / approved, with who and how long."""
        try:
            log = json.loads(self.stage_log or "[]")
        except Exception:
            log = []
        entry = {"event": event, "at": str(at), "by": frappe.session.user}
        entry.update({k: v for k, v in extra.items() if v not in (None, "")})
        log.append(entry)
        self.stage_log = json.dumps(log)

    def slip_datetime(self, slip):
        return get_datetime(f"{slip.date} {slip.time or '00:00:00'}")

    def validate_ready_for_approval(self):
        required = (
            ("details_of_defects", _("Details of Defects Found & Repair Done")),
            ("completed_by_employees", _("Completed By / Incharge")),
        )
        missing = [label for field, label in required if not self.get(field)]
        if missing:
            frappe.throw(_("Please fill {0} before sending for approval.").format(", ".join(missing)))

    def suggest_complaint_type(self):
        """New or Repeated: was the same machine repaired in the last 30 days?"""
        if self.complaint_type or not self.machine_name:
            return
        since = add_days(self.completion_date or nowdate(), -30)
        repeated = frappe.db.exists("Work Order Completion", {
            "machine_name": self.machine_name,
            "docstatus": 1,
            "completion_date": [">=", since],
            "name": ["!=", self.name],
        })
        self.complaint_type = "Repeated" if repeated else "New"

    def before_submit(self):
        if self.work_status != "Completed":
            frappe.throw(_("You can approve only when Work Status is 'Completed'."))
        self.approved_by = frappe.session.user
        self.approved_on = now_datetime()
        slip = frappe.db.get_value("Work Order Slip", self.work_order_slip, ["date", "time"], as_dict=True)
        if slip and slip.date:
            self.total_hours = round(max(time_diff_in_hours(self.approved_on, self.slip_datetime(slip)), 0), 2)
            if not flt(self.downtime_hours):
                self.downtime_hours = round(
                    max(self.total_hours - flt(self.approval_wait_hours) - flt(self.confirmation_wait_hours), 0), 2
                )

    def get_downtime(self, slip):
        if not (slip.date and self.completion_date):
            return 0
        start = get_datetime(f"{slip.date} {slip.time or '00:00:00'}")
        end = get_datetime(f"{self.completion_date} {self.completion_time or '00:00:00'}")
        hours = time_diff_in_hours(end, start)
        if hours < 0:
            frappe.throw(_("Completion Date/Time cannot be before the Slip Date/Time."))
        return round(hours, 1)

    def _sync_slip(self, status, completion):
        frappe.db.set_value("Work Order Slip", self.work_order_slip, {
            "work_status": status,
            "work_order_completion": completion,
        })

    def on_update(self):
        self._sync_slip(SLIP_STATUS.get(self.workflow_state, "In Progress"), self.name)
        from work_order_management.requester_confirmation import on_completion_update

        on_completion_update(self)

    def on_submit(self):
        self._sync_slip("Completed", self.name)

    def on_cancel(self):
        self._sync_slip("Not Started", None)
        from work_order_management.requester_confirmation import close_alerts

        close_alerts(self.name, _("Work order cancelled"))

    def on_trash(self):
        self._sync_slip("Not Started", None)
        from work_order_management.requester_confirmation import close_alerts

        close_alerts(self.name, _("Work order deleted"), delete=True)