# Work Permit / HSE Register popups
#
# On each step, the next party gets an on-screen popup (shared Work Order Alert system):
#   HSE Register bana          -> production department: "Work Permit banayein"
#   Issue Permit               -> receiver department: "Permit issued to you, assign an employee"
#   Send Back (receiver)       -> production department (with reason)
#   Accept & Start Work        -> production department (info)
#   Work Done - Call HSE       -> HSE team: "Assign an employee for close-out"
#   Send Back (HSE)            -> production + receiver (with reason)
#   Closed / Cancelled         -> production + receiver (info)
# Permit/Register colour: Red repeats every 2 min, Yellow every 5 min, others once.

import frappe
from frappe import _
from frappe.utils import now_datetime

from work_order_management import permit_workflow as wf
from work_order_management.alerts import ALERT, REPEAT_MINUTES, short

PERMIT = "Work Permit"
REGISTER = "HSE Register"
COLOUR_PRIORITY = {"Red": "Emergency", "Yellow": "Urgent"}


def priority_of(colour):
    return COLOUR_PRIORITY.get(colour or "", "Normal")


# ------------------------------------------------------------------ who

def users_with_role(users, role):
    users = [u for u in set(users or []) if u]
    if not users:
        return []
    return frappe.get_all(
        "Has Role", filters={"role": role, "parenttype": "User", "parent": ["in", users]}, pluck="parent"
    )


def department_permit_users(department):
    from work_order_management.dept_alerts import department_users

    return users_with_role(department_users(department), wf.PERMIT_ROLE)


def hse_users():
    users = frappe.get_all("Has Role", filters={"role": wf.HSE_ROLE, "parenttype": "User"}, pluck="parent")
    if not users:
        return []
    return frappe.get_all("User", filters={"name": ["in", users], "enabled": 1}, pluck="name")


# ------------------------------------------------------------------ create / close

def notify(doctype, name, users, title, note="", priority="Normal"):
    me = frappe.session.user
    for user in sorted(set(users or [])):
        if not user or user in (me, "Administrator", "Guest"):
            continue
        alert = frappe.get_doc({
            "doctype": ALERT,
            "reference_doctype": doctype,
            "reference_name": name,
            "user": user,
            "title": title,
            "note": note,
            "priority": priority,
            "status": "Open",
            "assigned_by": me,
            "assigned_on": now_datetime(),
        }).insert(ignore_permissions=True)
        from work_order_management.alerts import payload

        frappe.publish_realtime("wom_assignment", payload(alert.name), user=user, after_commit=True)


def close_alerts(doctype, name, reason, delete=False):
    for a in frappe.get_all(
        ALERT, filters={"reference_doctype": doctype, "reference_name": name}, fields=["name", "user", "status"]
    ):
        if a.status == "Open":
            frappe.publish_realtime("wom_alert_closed", {"name": a.name}, user=a.user, after_commit=True)
        if delete:
            frappe.delete_doc(ALERT, a.name, ignore_permissions=True, force=True)
        elif a.status == "Open":
            frappe.db.set_value(ALERT, a.name, {"status": "Closed", "closed_reason": reason}, update_modified=False)


# ------------------------------------------------------------------ events

def on_register_created(reg):
    notify(
        REGISTER, reg.name, department_permit_users(reg.department),
        _("HSE Register {0}: please raise a Work Permit").format(reg.name),
        reg.detail or "", priority_of(reg.color),
    )


def on_permit_step(doc, before):
    state = doc.workflow_state or wf.DRAFT
    prio = priority_of(doc.permit_color)
    no = doc.permit_no or doc.name
    reason = (doc.return_reason or "").strip()

    # close popups from the previous step (the permit has moved on)
    close_alerts(PERMIT, doc.name, _("Moved to {0}").format(state))
    if doc.hse_register and before is None:
        close_alerts(REGISTER, doc.hse_register, _("Work Permit {0} created").format(no))

    prod = department_permit_users(doc.department)
    recv = department_permit_users(doc.receiver_department)

    if state == wf.ISSUED:
        notify(PERMIT, doc.name, recv, _("Work Permit {0} issued to you: please assign an employee").format(no),
               doc.possible_hazards or "", prio)
    elif state == wf.DRAFT and before == wf.ISSUED:
        notify(PERMIT, doc.name, prod, _("Work Permit {0} sent back by the receiver").format(no), reason, prio)
    elif state == wf.WIP and before == wf.ISSUED:
        notify(PERMIT, doc.name, prod, _("Work Permit {0}: work has started").format(no),
               _("Employee: {0}").format(doc.permit_issued_to_name or doc.permit_issued_to or "-"))
    elif state == wf.WIP and before == wf.CLOSEOUT:
        notify(PERMIT, doc.name, prod + recv, _("Work Permit {0} sent back by HSE").format(no), reason, prio)
    elif state == wf.CLOSEOUT:
        notify(PERMIT, doc.name, hse_users(),
               _("Work Permit {0}: work finished, please assign an employee for close-out").format(no),
               _("Area: {0}").format(doc.hse_area or short(doc.department)), prio)
    elif state == wf.CLOSED:
        notify(PERMIT, doc.name, prod + recv, _("Work Permit {0} has been closed").format(no))
    elif state == wf.CANCELLED:
        notify(PERMIT, doc.name, prod + recv, _("Work Permit {0} has been cancelled").format(no), reason)


# ------------------------------------------------------------------ popup content

def generic_payload(a):
    priority = a.priority or "Normal"
    base = {
        "name": a.name,
        "doctype": a.reference_doctype,
        "docname": a.reference_name,
        "priority": priority,
        "repeat_minutes": REPEAT_MINUTES.get(priority),
        "heading": a.title or "",
        "note": frappe.utils.strip_html(a.note or "").strip(),
        "assigned_by": frappe.utils.get_fullname(a.assigned_by) if a.assigned_by else "",
        "assigned_on": str(a.assigned_on) if a.assigned_on else "",
        "times_shown": a.times_shown or 0,
        "last_shown": str(a.last_shown) if a.last_shown else "",
        "rows": [],
    }
    if a.reference_doctype == PERMIT:
        d = frappe.db.get_value(
            PERMIT, a.reference_name,
            ["permit_no", "permit_color", "hse_area", "department", "receiver_department", "workflow_state",
             "valid_from", "valid_until", "valid_until_work_complete", "permit_issued_to_name"],
            as_dict=True,
        ) or frappe._dict()
        base.update({
            "kind": _("WORK PERMIT"),
            "id": d.permit_no or a.reference_name,
            "subtitle": d.hse_area or short(d.department),
            "colour": d.permit_color or "",
            "state": d.workflow_state or wf.DRAFT,
            "open_label": _("Open Permit"),
        })
        valid = _("until work complete") if d.valid_until_work_complete else \
            f"{str(d.valid_from or '')[:5]} – {str(d.valid_until or '')[:5]}"
        base["rows"] = [
            [_("Production"), short(d.department)],
            [_("Receiver"), short(d.receiver_department)],
            [_("Status"), _(d.workflow_state or wf.DRAFT)],
            [_("Valid"), valid],
            [_("Employee"), d.permit_issued_to_name or ""],
        ]
    elif a.reference_doctype == REGISTER:
        d = frappe.db.get_value(
            REGISTER, a.reference_name, ["area", "department", "color", "employee_name", "date", "time"], as_dict=True
        ) or frappe._dict()
        base.update({
            "kind": _("HSE REGISTER"),
            "id": a.reference_name,
            "subtitle": d.area or short(d.department),
            "colour": d.color or "",
            "state": "",
            "open_label": _("Open & Create Permit"),
        })
        base["rows"] = [
            [_("Department"), short(d.department)],
            [_("HSE employee"), d.employee_name or ""],
            [_("Date"), f"{frappe.utils.formatdate(d.date)} {str(d.time or '')[:5]}" if d.date else ""],
        ]
    elif a.reference_doctype == "Work Order Completion":
        from work_order_management.requester_confirmation import payload_extra

        base.update(payload_extra(a))
    base["rows"] = [r for r in base["rows"] if r[1]]
    return base
