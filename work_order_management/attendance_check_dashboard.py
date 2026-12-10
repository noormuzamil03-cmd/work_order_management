# Copyright (c) 2026, ATS Synthetic (Pvt) Ltd
"""Attendance Check dashboard for the "Shift & Attendance" workspace.

Shows, for one day: how many attendance records there are, how many have been checked in the
Attendance Checking Tool, who checked how many (and when), department progress, a 7-day trend
and the latest checks. Read-only: it only reads Attendance and Attendance Check.

Counts follow the Attendance Checking Tool exactly:
    submitted Attendance (docstatus = 1) of the day,
    "checked" = an Attendance Check row for the same employee + date.

Install / update the dashboard (safe to run again, nothing is duplicated):
    bench --site atshr.com execute work_order_management.attendance_check_dashboard.build
It also runs by itself after every migrate (puts the block back if the workspace was reset).
Sites without HRMS / the Attendance Checking Tool are skipped, and a site without the
"Attendance Check" table simply shows nothing as checked.
"""

import json

import frappe
from frappe import _
from frappe.utils import add_days, getdate, today

WORKSPACE = "Shift & Attendance"
BLOCK = "Attendance Check Dashboard"


def _check_access():
    if not frappe.has_permission("Attendance", "read"):
        frappe.throw(_("Not permitted"), frappe.PermissionError)


def _dept_cond(department, vals):
    """Department is a tree: a parent includes its children (same rule as the checking tool)."""
    if not department:
        return ""
    d = frappe.db.get_value("Department", department, ["lft", "rgt", "parent_department"], as_dict=True)
    if not d:
        vals["department"] = department
        return " and a.department = %(department)s"
    if not d.parent_department:
        return ""  # root ("All Departments")
    vals.update(d_lft=d.lft, d_rgt=d.rgt)
    return " and a.department in (select name from `tabDepartment` where lft >= %(d_lft)s and rgt <= %(d_rgt)s)"


def _check_join(vals, date_from, date_to):
    """One check per employee + day (the first one saved), or an empty stand-in where the
    Attendance Check doctype is not installed.

    The checking tool can save the same attendance twice (e.g. Save pressed twice quickly:
    both requests see "not checked yet" and both insert). Joining the raw table would then
    count those records twice, so duplicates are folded here and the earliest check wins.
    """
    if frappe.db.table_exists("Attendance Check"):
        vals.update(ck_from=date_from, ck_to=date_to)
        return """(select x.employee, x.attendance_date, min(x.name) as name,
            substring_index(group_concat(x.checked_by order by x.creation, x.name separator '|~|'), '|~|', 1) as checked_by,
            substring_index(group_concat(ifnull(x.checked_by_name, '') order by x.creation, x.name separator '|~|'), '|~|', 1) as checked_by_name,
            min(x.creation) as creation
            from `tabAttendance Check` x
            where x.attendance_date between %(ck_from)s and %(ck_to)s
            group by x.employee, x.attendance_date)"""
    return ("(select null as name, null as employee, null as attendance_date, null as checked_by, "
            "null as checked_by_name, null as creation from dual where 1 = 0)")


def _who(name, user):
    return " ".join((name or user or "").split()) or _("Unknown")


@frappe.whitelist()
def get_dashboard(date=None, department=None):
    _check_access()
    # default: the latest day that has attendance (today's records are created later in the day)
    if not date:
        date = frappe.db.sql(
            "select max(attendance_date) from `tabAttendance` where docstatus = 1 and attendance_date <= %s",
            today(),
        )[0][0] or today()
    date = getdate(date)
    vals = {"date": date}
    dcond = _dept_cond(department, vals)
    ck = _check_join(vals, add_days(date, -6), date)   # covers the day and the 7-day trend

    base = f"""
        from `tabAttendance` a
        left join {ck} c on c.employee = a.employee and c.attendance_date = a.attendance_date
        where a.docstatus = 1 and a.attendance_date = %(date)s {dcond}
    """

    t = frappe.db.sql(
        f"select count(*) as total, coalesce(sum(if(c.name is null, 0, 1)), 0) as checked {base}", vals, as_dict=True
    )[0]
    total, checked = int(t.total or 0), int(t.checked or 0)

    status = frappe.db.sql(
        f"""select a.status, count(*) as total, coalesce(sum(if(c.name is null, 0, 1)), 0) as checked
        {base} group by a.status order by total desc""",
        vals,
        as_dict=True,
    )

    checkers = frappe.db.sql(
        f"""select c.checked_by as user, max(c.checked_by_name) as name, count(*) as n,
            min(c.creation) as first_at, max(c.creation) as last_at
        {base} and c.name is not null
        group by c.checked_by order by n desc""",
        vals,
        as_dict=True,
    )
    for r in checkers:
        r["name"] = _who(r.name, r.user)

    depts = frappe.db.sql(
        f"""select coalesce(a.department, '') as department, count(*) as total,
            coalesce(sum(if(c.name is null, 0, 1)), 0) as checked
        {base} group by a.department order by (count(*) - coalesce(sum(if(c.name is null, 0, 1)), 0)) desc, total desc""",
        vals,
        as_dict=True,
    )

    recent = frappe.db.sql(
        f"""select a.name as attendance, a.employee, a.employee_name, a.department, a.status,
            c.checked_by as user, c.checked_by_name as name, c.creation as checked_at
        {base} and c.name is not null
        order by c.creation desc limit 15""",
        vals,
        as_dict=True,
    )
    for r in recent:
        r["name"] = _who(r.name, r.user)

    # 7-day trend ending on the selected day
    tvals = dict(vals, start=add_days(date, -6))
    trend_rows = frappe.db.sql(
        f"""select a.attendance_date as d, count(*) as total, coalesce(sum(if(c.name is null, 0, 1)), 0) as checked
        from `tabAttendance` a
        left join {ck} c on c.employee = a.employee and c.attendance_date = a.attendance_date
        where a.docstatus = 1 and a.attendance_date between %(start)s and %(date)s {dcond}
        group by a.attendance_date""",
        tvals,
        as_dict=True,
    )
    by_day = {getdate(r.d): r for r in trend_rows}
    trend = []
    for i in range(6, -1, -1):
        d = add_days(date, -i)
        r = by_day.get(getdate(d))
        trend.append({"date": str(d), "total": int(r.total) if r else 0, "checked": int(r.checked) if r else 0})

    # when the checking happened: checks per hour of the day they were saved
    hours = frappe.db.sql(
        f"""select hour(c.creation) as h, date(c.creation) as day, count(*) as n
        {base} and c.name is not null group by date(c.creation), hour(c.creation) order by day, h""",
        vals,
        as_dict=True,
    )

    return {
        "date": str(date),
        "today": today(),
        "hours": [{"h": int(r.h), "day": str(r.day), "n": int(r.n)} for r in hours],
        "department": department or "",
        "total": total,
        "checked": checked,
        "unchecked": total - checked,
        "status": status,
        "checkers": checkers,
        "departments": depts,
        "recent": recent,
        "trend": trend,
        "user": frappe.session.user,
    }


@frappe.whitelist()
def get_records(date, kind="unchecked", department=None, status=None, checked_by=None,
                exact_department=None, check_day=None, check_hour=None):
    """Rows behind a card / chart click: unchecked, checked (optionally by one user), or one status."""
    _check_access()
    vals = {"date": getdate(date)}
    cond = _dept_cond(department, vals)
    ck = _check_join(vals, vals["date"], vals["date"])
    if kind == "unchecked":
        cond += " and c.name is null"
    elif kind == "checked":
        cond += " and c.name is not null"
    if status:
        cond += " and a.status = %(status)s"
        vals["status"] = status
    if checked_by:
        cond += " and c.checked_by = %(checked_by)s"
        vals["checked_by"] = checked_by
    if exact_department is not None:
        cond += " and coalesce(a.department, '') = %(exact_department)s"
        vals["exact_department"] = exact_department
    if check_day and check_hour not in (None, ""):
        cond += " and date(c.creation) = %(check_day)s and hour(c.creation) = %(check_hour)s"
        vals.update(check_day=getdate(check_day), check_hour=int(check_hour))
    rows = frappe.db.sql(
        f"""select a.name as attendance, a.employee, a.employee_name, a.department, a.status,
            a.in_time, a.out_time, c.checked_by_name as checked_by, c.creation as checked_at
        from `tabAttendance` a
        left join {ck} c on c.employee = a.employee and c.attendance_date = a.attendance_date
        where a.docstatus = 1 and a.attendance_date = %(date)s {cond}
        order by a.department, a.employee_name""",
        vals,
        as_dict=True,
    )
    for r in rows:
        r["in_time"] = str(r.in_time)[11:16] if r.in_time else ""
        r["out_time"] = str(r.out_time)[11:16] if r.out_time else ""
        r["checked_by"] = " ".join((r.checked_by or "").split())
        r["checked_at"] = str(r.checked_at)[:19] if r.checked_at else ""
    return rows


@frappe.whitelist()
def get_departments():
    _check_access()
    return frappe.get_all("Department", filters={"disabled": 0}, pluck="name", order_by="lft")


# ─────────────────────────────────────────────────────────── install
def ensure():
    """after_migrate: (re)install the block, never break a migrate."""
    try:
        build()
    except Exception:
        frappe.log_error(frappe.get_traceback(), "Attendance Check Dashboard install")


def build():
    from work_order_management.attendance_check_dashboard_ui import BLOCK_CSS, BLOCK_HTML, BLOCK_JS

    if not frappe.db.exists("Workspace", WORKSPACE) or not frappe.db.exists("DocType", "Attendance"):
        print(f"'{WORKSPACE}' workspace not found (HRMS not installed); dashboard skipped")
        return

    if frappe.db.exists("Custom HTML Block", BLOCK):
        blk = frappe.get_doc("Custom HTML Block", BLOCK)
        blk.update({"html": BLOCK_HTML, "style": BLOCK_CSS, "script": BLOCK_JS, "private": 0})
        blk.save(ignore_permissions=True)
    else:
        blk = frappe.new_doc("Custom HTML Block")
        blk.update({"html": BLOCK_HTML, "style": BLOCK_CSS, "script": BLOCK_JS, "private": 0})
        blk.name = BLOCK
        blk.set("__newname", BLOCK)
        blk.insert(ignore_permissions=True)

    ws = frappe.get_doc("Workspace", WORKSPACE)
    if not any(b.custom_block_name == BLOCK for b in ws.custom_blocks):
        ws.append("custom_blocks", {"custom_block_name": BLOCK, "label": BLOCK})

    # put the dashboard at the top; everything already on the workspace stays as it is
    content = json.loads(ws.content or "[]")
    content = [c for c in content if not (c.get("type") == "custom_block"
                                          and (c.get("data") or {}).get("custom_block_name") == BLOCK)]
    content.insert(0, {"id": frappe.generate_hash(length=10), "type": "custom_block",
                       "data": {"custom_block_name": BLOCK, "col": 12}})
    ws.content = json.dumps(content)
    # The standard workspace can carry links to doctypes that are not installed on this site
    # (e.g. HRMS "Overtime Type" / "Overtime Slip"); those rows are left exactly as they are,
    # so link validation is skipped for this save instead of failing the whole update.
    ws.flags.ignore_links = True
    ws.save(ignore_permissions=True)
    frappe.db.commit()
    frappe.clear_cache()
    print(f"'{BLOCK}' added at the top of the '{WORKSPACE}' workspace")
