# Requesting department confirmation (Work Order Completion)
#
# Flow:
#   Slip assigned -> assignee gets popup (alerts.py, unchanged)
#   Assignee finishes  -> Actions: "Send to Requester"  -> state "Pending Confirmation"
#       * requesting department users (Work Order User role) get a popup + list
#   Requester checks   -> "Confirm Work Done" -> "Pending Approval" (approver, unchanged)
#                      -> "Not Satisfied" (remarks required) -> "Rework Required"
#                         * assignee gets a popup with the reason
#
# Who may confirm is fixed when the work is sent (confirm_users on the Completion):
#   the person who raised the slip, plus active users of the requesting department and
#   its sub-departments, all with the Work Order User role.

import json

import frappe
from frappe import _
from frappe.utils import get_datetime, now_datetime, time_diff_in_hours

from work_order_management.alerts import ALERT, short

COMPLETION = "Work Order Completion"
SLIP = "Work Order Slip"
CONFIRMING = "Pending Confirmation"
USER_ROLE = "Work Order User"


# ------------------------------------------------------------------ who may confirm

def confirm_users_for(doc):
    from work_order_management.dept_alerts import department_users
    from work_order_management.permit_alerts import users_with_role

    slip = frappe.db.get_value(
        SLIP, doc.work_order_slip, ["owner", "requested_by", "requesting_department"], as_dict=True
    ) or frappe._dict()
    dept = doc.requesting_department or slip.requesting_department
    # The person who raised the slip always confirms; plus the department's Work Order Users
    raised_by = [u for u in (slip.requested_by, slip.owner) if u and u not in ("Administrator", "Guest")]
    users = users_with_role((department_users(dept) if dept else []) + raised_by, USER_ROLE) or raised_by
    return sorted(set(frappe.get_all("User", filters={"name": ["in", users or [""]], "enabled": 1}, pluck="name")))


def refresh_confirm_users():
    """Hourly: add people who joined the requesting department or got the Work Order User role
    after the work was sent for confirmation. Nobody already on the list is removed."""
    rows = frappe.get_all(COMPLETION, filters={"docstatus": 0, "workflow_state": CONFIRMING},
                          fields=["name", "work_order_slip", "requesting_department", "confirm_users"],
                          limit_page_length=0)
    for c in rows:
        have = allowed_users(c)
        want = confirm_users_for(c)
        add = [u for u in want if u not in have]
        if add:
            frappe.db.set_value(COMPLETION, c.name, "confirm_users", json.dumps(sorted(set(have + add))),
                                update_modified=False)
    frappe.db.commit()


def allowed_users(doc):
    try:
        return json.loads(doc.get("confirm_users") or "[]")
    except Exception:
        return []


def can_confirm(doc, user=None):
    user = user or frappe.session.user
    return user == "Administrator" or user in allowed_users(doc)


# ------------------------------------------------------------------ popups

def on_completion_update(doc):
    """Called from Work Order Completion.on_update."""
    before = doc.get_doc_before_save()
    prev = before.workflow_state if before else None
    state = doc.workflow_state
    if prev == state:
        return

    # the work order moved on: popups of the previous step are done
    close_alerts(doc.name, _("Moved to {0}").format(_(state or "Draft")))

    from work_order_management.permit_alerts import notify

    priority = frappe.db.get_value(SLIP, doc.work_order_slip, "priority") or doc.priority or "Normal"
    if state == CONFIRMING:
        notify(
            COMPLETION, doc.name, allowed_users(doc),
            _("Work order {0} is done: please check and confirm").format(doc.work_order_slip),
            doc.details_of_defects or "", priority,
        )
    elif state == "Rework Required" and prev == CONFIRMING:
        notify(
            COMPLETION, doc.name, assignee_users(doc),
            _("Work order {0} returned by {1}: not satisfied").format(
                doc.work_order_slip, short(doc.requesting_department) or _("requesting department")),
            doc.requester_remarks or "", priority,
        )


def assignee_users(doc):
    """Who did the work: the person who filled the Completion and whoever the slip is assigned to."""
    users = {doc.owner}
    assign = frappe.db.get_value(SLIP, doc.work_order_slip, "_assign")
    try:
        users.update(json.loads(assign or "[]"))
    except Exception:
        pass
    users = [u for u in users if u and u not in ("Administrator", "Guest")]
    return frappe.get_all("User", filters={"name": ["in", users or [""]], "enabled": 1}, pluck="name")


def close_alerts(name, reason, delete=False):
    from work_order_management.permit_alerts import close_alerts as close

    close(COMPLETION, name, reason, delete=delete)


def payload_extra(a):
    """Popup content for alerts on a Work Order Completion (used by permit_alerts.generic_payload)."""
    d = frappe.db.get_value(
        COMPLETION, a.reference_name,
        ["work_order_slip", "machine_name", "requesting_department", "assigned_department", "workflow_state",
         "completion_date", "completion_time"],
        as_dict=True,
    ) or frappe._dict()
    confirming = d.workflow_state == CONFIRMING
    done_at = f"{frappe.utils.formatdate(d.completion_date)} {str(d.completion_time or '')[:5]}" if d.completion_date else ""
    return {
        "kind": _("CONFIRM WORK") if confirming else _("RETURNED"),
        "id": d.work_order_slip or a.reference_name,
        "subtitle": d.machine_name or "",
        "colour": "",
        "state": d.workflow_state or "",
        "open_label": _("Review & Confirm") if confirming else _("Open Work Order"),
        "rows": [
            [_("Department"), f"{short(d.assigned_department)} → {short(d.requesting_department)}"
                if d.assigned_department or d.requesting_department else ""],
            [_("Work done"), done_at],
            [_("Status"), _(d.workflow_state or "")],
        ],
    }


# ------------------------------------------------------------------ list + actions

@frappe.whitelist()
def get_my_confirmations() -> dict:
    """Work orders waiting for the logged-in user's department to confirm, oldest first."""
    user = frappe.session.user
    filters = {"docstatus": 0, "workflow_state": CONFIRMING}
    if user != "Administrator":
        filters["confirm_users"] = ["like", f'%"{user}"%']
    rows = frappe.get_all(
        COMPLETION, filters=filters,
        fields=["name", "work_order_slip", "machine_name", "assigned_department", "requesting_department",
                "confirmation_since", "details_of_defects"],
        order_by="confirmation_since asc", limit_page_length=200,
    )
    # the banner shows the first rows; the number must be the real total (not capped at 200)
    total = len(rows) if len(rows) < 200 else frappe.db.count(COMPLETION, filters)
    prio = dict(frappe.get_all(
        SLIP, filters={"name": ["in", [r.work_order_slip for r in rows] or [""]]},
        fields=["name", "priority"], as_list=True,
    ))
    now = now_datetime()
    for r in rows:
        r["priority"] = prio.get(r.work_order_slip) or "Normal"
        r["waiting_hours"] = (round(max(time_diff_in_hours(now, get_datetime(r.confirmation_since)), 0), 1)
                              if r.confirmation_since else None)
    return {"rows": rows, "total": total}


@frappe.whitelist()
def set_requester_remarks(name: str, remarks: str | None = None) -> dict:
    """Saves the requester's remarks just before "Confirm Work Done" / "Not Satisfied"."""
    doc = frappe.get_doc(COMPLETION, name)
    if doc.workflow_state != CONFIRMING:
        frappe.throw(_("This work order is not waiting for confirmation."))
    if not can_confirm(doc):
        frappe.throw(_("Only the requesting department can confirm this work order."), frappe.PermissionError)
    frappe.db.set_value(COMPLETION, name, "requester_remarks", (remarks or "").strip() or None,
                        update_modified=False)
    return {"ok": True}
