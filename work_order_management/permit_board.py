# Work Permits workspace: who has which pending task
#
# Each user sees only their own lanes (and only their own permits within them):
#   HSE        : awaiting close-out, expired permits, registers without a permit, overall overview
#   Production : registers needing a permit, drafts to issue, returned permits, work in progress
#   Receiver   : issue hue (employee bhej kar accept karna), kaam jaari
# Permissions match the list view (permissions.permit_query / register_query): HSE sees everything,
# everyone else sees only their own department.

import frappe
from frappe import _
from frappe.utils import now_datetime, time_diff_in_hours

from work_order_management import permit_workflow as wf

LIMIT = 6
FIELDS = ["name", "permit_no", "permit_color", "hse_area", "department", "receiver_department", "workflow_state",
          "return_reason", "permit_date", "valid_from", "valid_until", "valid_until_work_complete", "valid_from_date",
          "valid_until_date", "modified",
          "permit_issued_to_name", "issued_on", "work_done_on", "creation"]


def short(d):
    return str(d).rsplit(" - ", 1)[0] if d else ""


def _age(since):
    if not since:
        return ""
    h = max(time_diff_in_hours(now_datetime(), since), 0)
    m = int(h * 60)
    return f"{m // 1440}d {m % 1440 // 60}h" if m >= 1440 else (f"{m // 60}h {m % 60:02d}m" if m >= 60 else f"{m}m")


def _row(p, since_field="modified", extra=""):
    from work_order_management.work_order_management.doctype.work_permit.work_permit import is_expired

    return {
        "doctype": "Work Permit",
        "name": p.name,
        "id": p.permit_no or p.name,
        "colour": p.permit_color or "",
        "area": p.hse_area or short(p.department),
        "who": extra,
        "age": _age(p.get(since_field) or p.modified),
        "expired": is_expired(p),
        "note": (p.return_reason or "")[:80] if p.workflow_state == wf.DRAFT else "",
    }


def _task(key, title, hint, rows, route, tone=""):
    return {"key": key, "title": title, "hint": hint, "count": len(rows), "rows": rows[:LIMIT], "route": route,
            "tone": tone}


@frappe.whitelist()
def get_permit_board() -> dict:
    from work_order_management.permissions import has_permit_full_access, user_departments

    user = frappe.session.user
    roles = set(frappe.get_roles(user))
    hse = wf.HSE_ROLE in roles or has_permit_full_access(user)
    depts = set(user_departments(user))
    permit_user = wf.PERMIT_ROLE in roles
    # Administrator / System Manager: every lane, every department (plant-wide view)
    admin = user == "Administrator" or "System Manager" in roles
    in_mine = (lambda d: True) if admin else (lambda d: d in depts)

    if not (hse or permit_user or admin):
        return {"lanes": [], "overview": {}, "allowed": False}

    open_permits = frappe.get_list(
        "Work Permit", filters={"workflow_state": ["in", list(wf.OPEN_STATES)]}, fields=FIELDS,
        order_by="modified asc", limit_page_length=0,
    )
    overview = {s: 0 for s in wf.OPEN_STATES}
    for p in open_permits:
        overview[p.workflow_state or wf.DRAFT] = overview.get(p.workflow_state or wf.DRAFT, 0) + 1

    regs = frappe.get_list("HSE Register", filters={"status": "Pending"},
                           fields=["name", "area", "department", "color", "creation", "employee_name"],
                           order_by="creation asc", limit_page_length=500)
    with_permit = set()
    if regs:
        with_permit = set(frappe.get_all("Work Permit", filters={"hse_register": ["in", [r.name for r in regs]]},
                                         pluck="hse_register"))
    waiting_regs = [r for r in regs if r.name not in with_permit]

    def reg_row(r):
        return {"doctype": "HSE Register", "name": r.name, "id": r.name, "colour": r.color or "",
                "area": r.area or short(r.department), "who": short(r.department), "age": _age(r.creation),
                "expired": False, "note": ""}

    lanes = []

    # ---------------- HSE
    if hse:
        closeout = [p for p in open_permits if p.workflow_state == wf.CLOSEOUT]
        expired = [p for p in open_permits if _row(p)["expired"]]
        lanes.append({
            "key": "hse", "title": _("HSE"), "subtitle": _("Close-outs, expired permits and new registers"),
            "tasks": [
                _task("closeout", _("Awaiting close-out"), _("Assign an HSE employee, record FT / LT, then close or cancel"),
                      [_row(p, "work_done_on", short(p.department)) for p in closeout],
                      {"doctype": "Work Permit", "filters": {"workflow_state": wf.CLOSEOUT}}, "warn"),
                _task("expired", _("Expired permits"), _("Validity has lapsed. Stop the work, or extend or cancel the permit"),
                      [_row(p, "issued_on", short(p.receiver_department)) for p in expired],
                      {"doctype": "Work Permit", "filters": {"name": ["in", [p.name for p in expired] or [""]]}}, "bad"),
                _task("noperm", _("Registers without a permit"), _("Production department has been notified"),
                      [reg_row(r) for r in waiting_regs],
                      {"doctype": "HSE Register", "filters": {"status": "Pending"}}),
            ],
        })

    # ---------------- Production (my department = permit department)
    if admin or (permit_user and depts):
        mine = [p for p in open_permits if in_mine(p.department)]
        my = {} if admin else {"department": ["in", sorted(depts)]}
        my_regs = [r for r in waiting_regs if in_mine(r.department)]
        drafts = [p for p in mine if p.workflow_state == wf.DRAFT]
        returned = [p for p in drafts if p.return_reason]
        lanes.append({
            "key": "production", "title": _("Production"),
            "subtitle": _("All departments (production)") if admin else _("Permits raised by your department"),
            "tasks": [
                _task("create", _("Permits to be raised"), _("Open the HSE Register and click 'Create Work Permit'"),
                      [reg_row(r) for r in my_regs], {"doctype": "HSE Register", "filters": {"status": "Pending", **my}}, "warn"),
                _task("returned", _("Returned for correction"), _("Sent back by the receiver with a reason"),
                      [_row(p, "modified", short(p.receiver_department)) for p in returned],
                      {"doctype": "Work Permit", "filters": {"workflow_state": wf.DRAFT, "return_reason": ["is", "set"], **my}}, "bad"),
                _task("issue", _("Ready to issue"), _("Complete details and safety checks, then 'Issue Permit'"),
                      [_row(p, "creation", short(p.receiver_department)) for p in drafts if not p.return_reason],
                      {"doctype": "Work Permit", "filters": {"workflow_state": wf.DRAFT, **my}}),
                _task("done", _("In progress: call HSE when work is finished"), _("'Work Done - Call HSE'"),
                      [_row(p, "issued_on", short(p.receiver_department)) for p in mine if p.workflow_state == wf.WIP],
                      {"doctype": "Work Permit", "filters": {"workflow_state": wf.WIP, **my}}),
            ],
        })

    # ---------------- Receiver (my department = receiver department)
    if admin or (permit_user and depts):
        recv = [p for p in open_permits if in_mine(p.receiver_department)]
        rv = {} if admin else {"receiver_department": ["in", sorted(depts)]}
        lanes.append({
            "key": "receiver", "title": _("Receiver (maintenance)"),
            "subtitle": _("All departments (receiver)") if admin else _("Permits issued to your department"),
            "tasks": [
                _task("accept", _("Awaiting acceptance"), _("Assign employee and supervisor, then 'Accept & Start Work'"),
                      [_row(p, "issued_on", short(p.department)) for p in recv if p.workflow_state == wf.ISSUED],
                      {"doctype": "Work Permit", "filters": {"workflow_state": wf.ISSUED, **rv}}, "warn"),
                _task("working", _("Work in progress"), _("Production will call HSE once the work is finished"),
                      [_row(p, "issued_on", p.permit_issued_to_name or short(p.department)) for p in recv
                       if p.workflow_state == wf.WIP],
                      {"doctype": "Work Permit", "filters": {"workflow_state": wf.WIP, **rv}}),
            ],
        })

    # empty lanes (no tasks) go last
    for lane in lanes:
        lane["total"] = sum(t["count"] for t in lane["tasks"])

    month_start = frappe.utils.get_first_day(frappe.utils.nowdate())
    closed_month = len(frappe.get_list("Work Permit", filters={"workflow_state": wf.CLOSED,
                                                               "closed_on": [">=", month_start]}, pluck="name",
                                       limit_page_length=0))
    return {
        "allowed": True,
        "is_hse": hse,
        "is_admin": admin,
        "departments": sorted(short(d) for d in depts),
        "lanes": lanes,
        "overview": overview,
        "waiting_registers": len(waiting_regs),
        "closed_month": closed_month,
    }
