# Assignment popup (Work Order Alert)
#
# Jab Work Order Slip kisi user ko assign hota hai (ToDo banta hai):
#   1. "Work Order Alert" record banta hai (kis ko, kab, kis priority ka)
#   2. usi waqt us user ki screen par realtime popup jata hai
#   3. Emergency / Urgent ho to popup har kuch minute baad dobara aata hai,
#      jab tak user "Acknowledge" ya "Start Work" na dabaye
#   4. Assignment hat jaye, kaam ho jaye ya slip cancel ho to alert khud band ho jata hai
#
# Repeat interval (minutes) neeche REPEAT_MINUTES mein hai.

import frappe
from frappe import _
from frappe.utils import get_datetime, now_datetime, time_diff_in_seconds

ALERT = "Work Order Alert"
SLIP = "Work Order Slip"

# priority -> popup kitne minute baad dobara aaye (None = sirf aik dafa)
REPEAT_MINUTES = {"Emergency": 2, "Urgent": 5, "Normal": None}
# kaam ho chuka (requester ya approver ke paas): assignee ka popup band
DONE_STATUSES = ("Pending Confirmation", "Pending Approval", "Completed")


def short(dept):
    return str(dept).rsplit(" - ", 1)[0] if dept else ""


# ------------------------------------------------------------------ hooks

def on_todo_insert(todo, method=None):
    """ToDo after_insert: slip assign hua -> alert + popup."""
    if todo.reference_type != SLIP or not todo.reference_name or not todo.allocated_to:
        return
    if todo.status != "Open" or todo.allocated_to == frappe.session.user:
        return  # "Assign to me" par khud ko popup nahi

    slip = frappe.db.get_value(SLIP, todo.reference_name, ["priority", "docstatus", "work_status"], as_dict=True)
    if not slip or slip.docstatus == 2 or slip.work_status in DONE_STATUSES:
        return

    # pehle se open alert ho (dobara assign) to naya na banao
    existing = frappe.db.get_value(
        ALERT, {"work_order_slip": todo.reference_name, "user": todo.allocated_to, "status": "Open"}, "name"
    )
    if existing:
        frappe.db.set_value(ALERT, existing, {"todo": todo.name, "last_shown": None}, update_modified=False)
        alert = existing
    else:
        alert = frappe.get_doc({
            "doctype": ALERT,
            "reference_doctype": SLIP,
            "reference_name": todo.reference_name,
            "title": _("Work order {0} assigned").format(todo.reference_name),
            "work_order_slip": todo.reference_name,
            "user": todo.allocated_to,
            "priority": slip.priority or "Normal",
            "status": "Open",
            "assigned_by": todo.assigned_by or frappe.session.user,
            "assigned_on": now_datetime(),
            "todo": todo.name,
            "note": todo.description,
        }).insert(ignore_permissions=True).name

    frappe.publish_realtime(
        "wom_assignment", payload(alert), user=todo.allocated_to, after_commit=True
    )


def on_todo_update(todo, method=None):
    """Assignment band / cancel hui to alert bhi band."""
    if todo.reference_type != SLIP or todo.status == "Open":
        return
    for name, user in frappe.get_all(
        ALERT, filters={"todo": todo.name, "status": "Open"}, fields=["name", "user"], as_list=True
    ):
        close(name, user, _("Assignment {0}").format(_(todo.status).lower()))


def on_slip_change(doc, method=None):
    """Kaam ho gaya / slip cancel ya delete -> sab open alerts band. Priority badli to update."""
    if method == "on_trash":
        # slip delete ho raha hai: us ke alerts bhi hata do (warna link ki wajah se delete ruk jata)
        for a in frappe.get_all(ALERT, filters={"work_order_slip": doc.name}, fields=["name", "user", "status"]):
            if a.status == "Open":
                frappe.publish_realtime("wom_alert_closed", {"name": a.name}, user=a.user, after_commit=True)
            frappe.delete_doc(ALERT, a.name, ignore_permissions=True, force=True)
        return

    reason = None
    if doc.docstatus == 2:
        reason = _("Work order cancelled")
    elif doc.get("work_status") in DONE_STATUSES:
        reason = _("Work done")

    open_alerts = frappe.get_all(
        ALERT, filters={"work_order_slip": doc.name, "status": "Open"}, fields=["name", "user", "priority"]
    )
    for a in open_alerts:
        if reason:
            close(a.name, a.user, reason)
        elif (doc.get("priority") or "Normal") != a.priority:
            frappe.db.set_value(ALERT, a.name, "priority", doc.priority, update_modified=False)


def close(name, user, reason):
    frappe.db.set_value(ALERT, name, {"status": "Closed", "closed_reason": reason}, update_modified=False)
    frappe.publish_realtime("wom_alert_closed", {"name": name}, user=user, after_commit=True)


# ------------------------------------------------------------------ data for the popup

def payload(name):
    a = frappe.db.get_value(
        ALERT, name,
        ["name", "work_order_slip", "priority", "assigned_by", "assigned_on", "note", "times_shown", "last_shown",
         "reference_doctype", "reference_name", "title"],
        as_dict=True,
    )
    if a.reference_doctype and a.reference_doctype != SLIP:
        from work_order_management.permit_alerts import generic_payload

        return generic_payload(a)
    s = frappe.db.get_value(
        SLIP, a.work_order_slip,
        ["machine_name", "defect_description", "requesting_department", "assigned_department",
         "requested_by_name", "date", "time", "work_status", "priority"],
        as_dict=True,
    ) or frappe._dict()
    priority = s.priority or a.priority or "Normal"
    return {
        "name": a.name,
        "slip": a.work_order_slip,
        "doctype": SLIP,
        "docname": a.work_order_slip,
        "priority": priority,
        "repeat_minutes": REPEAT_MINUTES.get(priority),
        "machine": s.machine_name or "",
        "fault": s.defect_description or "",
        "from_dept": short(s.requesting_department),
        "to_dept": short(s.assigned_department),
        "requested_by": s.requested_by_name or "",
        "work_status": s.work_status or "Not Started",
        "assigned_by": frappe.utils.get_fullname(a.assigned_by) if a.assigned_by else "",
        "assigned_on": str(a.assigned_on) if a.assigned_on else "",
        "fault_at": f"{s.date} {s.time or ''}".strip() if s.date else "",
        "note": clean_note(a.note, a.work_order_slip),
        "times_shown": a.times_shown or 0,
        "last_shown": str(a.last_shown) if a.last_shown else "",
    }


def clean_note(note, slip):
    text = frappe.utils.strip_html(note or "").strip()
    return "" if text in ("", f"Work Order {slip}") else text


@frappe.whitelist()
def get_my_alerts() -> dict:
    """Login / page load par: is user ke open alerts."""
    rows = frappe.get_all(
        ALERT, filters={"user": frappe.session.user, "status": "Open"}, pluck="name",
        order_by="creation asc", limit=20,
    )
    alerts = []
    for name in rows:
        p = payload(name)
        if p.get("doctype") == SLIP and p.get("work_status") in DONE_STATUSES:
            close(name, frappe.session.user, _("Work done"))
            continue
        alerts.append(p)
    alerts.sort(key=lambda p: ({"Emergency": 0, "Urgent": 1}.get(p["priority"], 2), p["assigned_on"]))
    return {"alerts": alerts, "repeat": REPEAT_MINUTES, "now": str(now_datetime())}


@frappe.whitelist()
def claim_show(name: str) -> dict:
    """Popup dikhane se pehle: kai tabs khule hon to sirf aik mein dikhe."""
    a = frappe.db.get_value(
        ALERT, name, ["user", "status", "priority", "last_shown", "times_shown"], as_dict=True, for_update=True
    )
    if not a or a.user != frappe.session.user or a.status != "Open":
        return {"show": False}
    now = now_datetime()
    if a.last_shown:
        minutes = REPEAT_MINUTES.get(a.priority)
        if not minutes:
            return {"show": False}
        if time_diff_in_seconds(now, get_datetime(a.last_shown)) < minutes * 60 - 15:
            return {"show": False}
    frappe.db.set_value(
        ALERT, name, {"last_shown": now, "times_shown": (a.times_shown or 0) + 1}, update_modified=False
    )
    return {"show": True, "times_shown": (a.times_shown or 0) + 1}


@frappe.whitelist()
def respond(name: str, action: str) -> dict:
    """action: 'ack' (Acknowledge) ya 'start' (Start Work: slip In Progress)."""
    a = frappe.db.get_value(ALERT, name, ["user", "status", "work_order_slip", "assigned_on", "reference_doctype"],
                            as_dict=True)
    if not a or a.user != frappe.session.user:
        frappe.throw(_("Not permitted"), frappe.PermissionError)
    if a.status != "Open":
        return {"ok": True}

    now = now_datetime()
    started = False
    if action == "start" and a.work_order_slip and (a.reference_doctype or SLIP) == SLIP:
        slip = frappe.get_doc(SLIP, a.work_order_slip)
        if slip.docstatus == 1 and (slip.work_status or "Not Started") in ("Not Started", "Rework Required"):
            slip.db_set("work_status", "In Progress", notify=True)
            slip.add_comment("Info", _("{0} started work (from assignment alert)").format(
                frappe.utils.get_fullname(frappe.session.user)))
            started = True

    frappe.db.set_value(ALERT, name, {
        "status": "Acknowledged",
        "response": _("Started Work") if action == "start" else _("Acknowledged"),
        "acknowledged_on": now,
        "response_minutes": round(time_diff_in_seconds(now, get_datetime(a.assigned_on)) / 60, 1) if a.assigned_on else None,
    }, update_modified=False)
    # dosre khule tabs se bhi popup hata do
    frappe.publish_realtime("wom_alert_closed", {"name": name}, user=frappe.session.user, after_commit=True)
    return {"ok": True, "started": started}
