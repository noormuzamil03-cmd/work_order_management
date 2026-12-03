# Work Permit (Written Authorization) - same as the ATS work permit paper / HTML form.
#
# Workflow (permit_workflow.py): Draft -> Issued -> Work In Progress -> Pending HSE Close-out -> Closed
# Here: who (which department) may advance each step, what must be filled in at that step,
# auto-filled values (Permit No, Reference No, IT), and the HSE Register status.

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.naming import make_autoname
from frappe.utils import formatdate, get_datetime, getdate, now_datetime, nowdate, nowtime

from work_order_management import permit_workflow as wf

CHECKS = ("check_1", "check_2", "check_3", "check_4", "check_5", "check_6", "check_7")
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def _is_admin(user=None):
    user = user or frappe.session.user
    return user == "Administrator" or "System Manager" in frappe.get_roles(user)


def _in_department(department, user=None):
    """Is the user (via Employee record) in this department or its parent/child?"""
    from work_order_management.dept_alerts import department_tree
    from work_order_management.permissions import user_departments

    if not department:
        return False
    mine = set(user_departments(user or frappe.session.user))
    return bool(mine & set(department_tree(department))) or department in mine


class WorkPermit(Document):
    # ------------------------------------------------------------ auto values
    def before_insert(self):
        self.permit_date = self.permit_date or nowdate()
        if not self.permit_no:
            self.permit_no = make_autoname("WP-.YYYY.-.####", doc=self)
        self.reference_no = formatdate(self.permit_date, "dd-MM-yyyy")
        self.valid_from_date = self.valid_from_date or self.permit_date
        if self.hse_register and not self.permit_color:
            self.permit_color = frappe.db.get_value("HSE Register", self.hse_register, "color")

    def onload(self):
        self.set_onload("expired", is_expired(self))
        names = {}
        for f in ("issued_by", "accepted_by", "work_done_by", "closed_by", "owner"):
            u = self.get(f)
            if u and u not in names:
                names[u] = frappe.utils.get_fullname(u)
        self.set_onload("user_names", names)

    def validate(self):
        # From (date) is locked: today on a new permit, the saved value afterwards
        old = None if self.is_new() else self.get_doc_before_save()
        if old and old.valid_from_date:
            self.valid_from_date = old.valid_from_date
        elif self.is_new():
            self.valid_from_date = nowdate()
        # From (time) likewise: creation time, cannot be changed later
        if old and old.valid_from:
            self.valid_from = old.valid_from
        elif self.is_new() or not self.valid_from:
            self.valid_from = nowtime()
        # Day = weekday of From (date); empty Until (date) defaults to From (date) (next day if past midnight)
        if self.valid_from_date:
            self.valid_day = WEEKDAYS[getdate(self.valid_from_date).weekday()]
            if not self.valid_until_work_complete and self.valid_until and not self.valid_until_date:
                self.valid_until_date = self.valid_from_date
                if self.valid_from and str(self.valid_until) <= str(self.valid_from):
                    self.valid_until_date = frappe.utils.add_days(self.valid_from_date, 1)
        window = validity_window(self)
        if window and window[1] <= window[0]:
            frappe.throw(_("Validity: 'Until' must be later than 'From'."))
        # colour is fixed by the HSE Register: a permit cannot have a different colour
        if self.hse_register:
            reg_colour = frappe.db.get_value("HSE Register", self.hse_register, "color")
            if reg_colour:
                self.permit_color = reg_colour
        if self.valid_until_work_complete:
            self.valid_until = None
            self.valid_until_date = None
        if self.permit_date and not self.reference_no:
            self.reference_no = formatdate(self.permit_date, "dd-MM-yyyy")
        self._check_step()

    # ------------------------------------------------------------ workflow steps
    def _check_step(self):
        old = self.get_doc_before_save()
        before = (old.workflow_state if old else None) or wf.DRAFT
        after = self.workflow_state or wf.DRAFT
        if before == after:
            if old:
                self._check_editor(after)
            return
        user = frappe.session.user
        admin = _is_admin(user)
        hse = wf.HSE_ROLE in frappe.get_roles(user)

        def need(fields, step):
            missing = [self.meta.get_label(f) for f in fields if not (self.get(f) or "").__str__().strip()]
            if missing:
                frappe.throw(_("Please complete the following before {0}: {1}").format(step, ", ".join(missing)),
                             title=_("Missing information"))

        def must_be(department, who):
            if not admin and not _in_department(department, user):
                frappe.throw(_("This step can only be performed by {0} users ({1}).").format(who, department or "-"),
                             frappe.PermissionError)

        if before == wf.DRAFT and after == wf.ISSUED:
            must_be(self.department, _("production department"))
            need(["hse_register", "department", "receiver_department", "valid_from_date", "valid_from", "valid_day",
                  "possible_hazards",
                  *CHECKS], _("Issue Permit"))
            if not self.valid_until_work_complete:
                need(["valid_until_date", "valid_until"], _("Issue Permit"))
            if any(self.get(c) == "No" for c in CHECKS if c != "check_6") and not (self.checks_remarks or "").strip():
                frappe.throw(_("One or more safety checks are marked 'No'. Please state the reason and the safety arrangement in place."))
            if self.check_6 == "Yes" and not (self.fire_co2 or self.fire_dcp or self.fire_afff):
                frappe.throw(_("Check 6 is 'Yes': select at least one fire extinguisher (CO2 / DCP / AFFF)."))
            self.tag_it = nowtime()
            self.issued_on = now_datetime()
            self.issued_by = user
            self.return_reason = None

        elif before == wf.ISSUED and after == wf.WIP:
            must_be(self.receiver_department, _("receiver department"))
            need(["permit_issued_to", "site_supervisor"], _("Accept & Start Work"))
            self.accepted_on = now_datetime()
            self.accepted_by = user
            self.return_reason = None

        elif before == wf.ISSUED and after == wf.DRAFT:
            must_be(self.receiver_department, _("receiver department"))
            if not (self.return_reason or "").strip():
                frappe.throw(_("A reason is required to send the permit back."))

        elif before == wf.WIP and after == wf.CLOSEOUT:
            if not admin and not (_in_department(self.department, user) or _in_department(self.receiver_department, user)):
                frappe.throw(_("This step can only be performed by the production or receiver department."),
                             frappe.PermissionError)
            self.work_done_on = now_datetime()
            self.work_done_by = user
            self.return_reason = None

        elif before == wf.CLOSEOUT and after == wf.WIP:
            if not (admin or hse):
                frappe.throw(_("Only HSE can send the permit back."), frappe.PermissionError)
            if not (self.return_reason or "").strip():
                frappe.throw(_("A reason is required to send the permit back."))

        elif after == wf.CLOSED:
            if not (admin or hse):
                frappe.throw(_("Only HSE can close the permit."), frappe.PermissionError)
            need(["tag_ft", "tag_lt", "tag_employee", "work_status"], _("Close Permit"))
            self.receiver_date = self.receiver_date or nowdate()
            self.receiver_time = self.receiver_time or nowtime()
            self.issuer_date = self.issuer_date or nowdate()
            self.issuer_time = self.issuer_time or nowtime()
            self.closed_on = now_datetime()
            self.closed_by = user

        elif after == wf.CANCELLED:
            if not (admin or hse):
                frappe.throw(_("Only HSE can cancel the permit."), frappe.PermissionError)
            if not (self.return_reason or "").strip():
                frappe.throw(_("A reason is required to cancel the permit."))
            self.closed_on = now_datetime()
            self.closed_by = user

    def _check_editor(self, state):
        """Save without a step change: only the party currently responsible may edit (no editing another department's part)."""
        user = frappe.session.user
        if _is_admin(user):
            return
        hse = wf.HSE_ROLE in frappe.get_roles(user)
        prod = _in_department(self.department, user)
        recv = _in_department(self.receiver_department, user)
        allowed = {
            wf.DRAFT: prod or hse,
            wf.ISSUED: recv,
            wf.WIP: prod or recv,
            wf.CLOSEOUT: hse,
        }.get(state, False)
        if not allowed:
            frappe.throw(_("You cannot edit this permit at this stage ({0}). Currently with: {1}").format(
                _(state), {wf.DRAFT: _("production"), wf.ISSUED: _("receiver"), wf.WIP: _("production / receiver"),
                           wf.CLOSEOUT: _("HSE")}.get(state, "-")), frappe.PermissionError)

    def on_update(self):
        old = self.get_doc_before_save()
        if self.hse_register and (not old or old.workflow_state != self.workflow_state):
            update_register_status(self.hse_register)
        if not old or old.workflow_state != self.workflow_state:
            from work_order_management.permit_alerts import on_permit_step

            on_permit_step(self, old.workflow_state if old else None)

    def on_trash(self):
        from work_order_management.permit_alerts import close_alerts

        close_alerts("Work Permit", self.name, _("Permit deleted"), delete=True)

    def after_delete(self):
        if self.hse_register:
            update_register_status(self.hse_register)


def validity_window(doc):
    """(start, end) datetime. Uses From/Until dates when set, otherwise permit_date for older permits."""
    if doc.get("valid_until_work_complete") or not doc.get("valid_until"):
        return None
    from_date = doc.get("valid_from_date") or doc.get("permit_date")
    if not from_date:
        return None
    start = get_datetime(f"{from_date} {doc.get('valid_from') or '00:00:00'}")
    until_date = doc.get("valid_until_date")
    end = get_datetime(f"{until_date or from_date} {doc.valid_until}")
    if not until_date and end <= start:  # older permits: window crosses midnight
        end = frappe.utils.add_to_date(end, days=1)
    return start, end


def is_expired(doc, now=None):
    """Has an open permit's validity lapsed? (Never, if valid until work complete.)"""
    if doc.get("workflow_state") not in (wf.ISSUED, wf.WIP):
        return False
    window = validity_window(doc)
    return bool(window) and (now or now_datetime()) > window[1]


def update_register_status(register):
    """HSE Register: Pending while any permit is open; OK + Close Date once all are Closed/Cancelled."""
    if not frappe.db.exists("HSE Register", register):
        return
    states = frappe.get_all("Work Permit", filters={"hse_register": register}, pluck="workflow_state")
    open_ = [s for s in states if (s or wf.DRAFT) in wf.OPEN_STATES]
    closed = [s for s in states if s == wf.CLOSED]
    if not open_ and closed:
        frappe.db.set_value("HSE Register", register, {"status": "OK", "close_date": nowdate()})
    else:
        frappe.db.set_value("HSE Register", register, {"status": "Pending", "close_date": None})
