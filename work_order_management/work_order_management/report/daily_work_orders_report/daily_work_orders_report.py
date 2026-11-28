import frappe
from frappe import _
from frappe.utils import flt, get_datetime, now_datetime, time_diff_in_hours

from work_order_management.permissions import slip_condition_for


def execute(filters=None):
    filters = frappe._dict(filters or {})
    if filters.from_date and filters.to_date and filters.from_date > filters.to_date:
        frappe.throw(_("From Date cannot be after To Date"))
    return get_columns(), get_data(filters)


def get_columns():
    return [
        {"label": _("Work Order ID"), "fieldname": "work_order", "fieldtype": "Link",
         "options": "Work Order Slip", "width": 120},
        {"label": _("Reference"), "fieldname": "reference_no", "fieldtype": "Data", "width": 100},
        {"label": _("Fault Date"), "fieldname": "fault_date", "fieldtype": "Date", "width": 100},
        {"label": _("OK Date"), "fieldname": "ok_date", "fieldtype": "Date", "width": 100},
        {"label": _("Fault Time"), "fieldname": "fault_time", "fieldtype": "Data", "width": 85},
        {"label": _("OK Time"), "fieldname": "ok_time", "fieldtype": "Data", "width": 85},
        {"label": _("Repair Downtime (DD:HH:MM)"), "fieldname": "downtime", "fieldtype": "Data", "width": 170},
        {"label": _("Approval Wait (DD:HH:MM)"), "fieldname": "approval_wait", "fieldtype": "Data", "width": 170},
        {"label": _("Total (DD:HH:MM)"), "fieldname": "total_time", "fieldtype": "Data", "width": 130},
        {"label": _("Shift"), "fieldname": "shift", "fieldtype": "Link", "options": "Shift Type", "width": 110},
        {"label": _("Issuing Department"), "fieldname": "issuing_department", "fieldtype": "Link",
         "options": "Department", "width": 160},
        {"label": _("Receiving Department"), "fieldname": "receiving_department", "fieldtype": "Link",
         "options": "Department", "width": 160},
        {"label": _("Fault Description"), "fieldname": "fault_description", "fieldtype": "Data", "width": 280},
        {"label": _("Remarks"), "fieldname": "remarks", "fieldtype": "Data", "width": 220},
        {"label": _("Completed By"), "fieldname": "completed_by_names", "fieldtype": "Data", "width": 180},
        {"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 140},
        {"label": _("Type"), "fieldname": "complaint_type", "fieldtype": "Data", "width": 90},
        {"label": _("Rework"), "fieldname": "rework_count", "fieldtype": "Int", "width": 75},
    ]


def get_data(filters):
    conditions = ["s.docstatus = 1"]
    params = {}

    # Only work orders this user is allowed to see
    perm = slip_condition_for(frappe.session.user, "s")
    if perm:
        conditions.append(perm)

    if filters.from_date:
        conditions.append("s.date >= %(from_date)s")
        params["from_date"] = filters.from_date
    if filters.to_date:
        conditions.append("s.date <= %(to_date)s")
        params["to_date"] = filters.to_date
    if filters.status == "Open":
        conditions.append("IFNULL(s.work_status, '') != 'Completed'")
    elif filters.status:
        conditions.append("s.work_status = %(status)s")
        params["status"] = filters.status

    rows = frappe.db.sql(
        f"""
        SELECT
            s.name AS work_order, s.reference_no, s.date AS fault_date, s.time AS fault_time,
            s.shift, s.requesting_department AS issuing_department,
            s.assigned_department AS receiving_department,
            s.defect_description AS fault_description, s.work_status AS status,
            c.completion_date AS ok_date, c.completion_time AS ok_time,
            c.remarks, c.completed_by, c.complaint_type,
            c.downtime_hours, c.approval_wait_hours, c.total_hours, c.rework_count,
            c.pending_since, c.approved_on,
            (SELECT GROUP_CONCAT(ce.employee_name ORDER BY ce.idx SEPARATOR ', ')
             FROM `tabWork Order Completion Employee` ce WHERE ce.parent = c.name) AS completed_by_names
        FROM `tabWork Order Slip` s
        LEFT JOIN `tabWork Order Completion` c
            ON c.work_order_slip = s.name AND c.docstatus != 2
        WHERE {" AND ".join(conditions)}
        ORDER BY s.date, s.time, s.name
        """,
        params,
        as_dict=True,
    )

    for r in rows:
        set_times(r)
        r.fault_time = hhmm(r.fault_time)
        r.ok_time = hhmm(r.ok_time)
    return rows


def hhmm(t):
    """Time value -> 'HH:MM'."""
    if not t:
        return ""
    parts = str(t).split(":")
    try:
        return f"{int(parts[0]):02d}:{int(parts[1]):02d}"
    except Exception:
        return str(t)


WORK_DONE = ("Pending Approval", "Completed")


def dhm(hours, suffix=""):
    """Hours -> DD:HH:MM."""
    if hours is None:
        return ""
    minutes = int(round(max(flt(hours), 0) * 60))
    days, rest = divmod(minutes, 1440)
    h, m = divmod(rest, 60)
    return f"{days:02d}:{h:02d}:{m:02d}{suffix}"


def set_times(r):
    """Downtime is split so the approver's delay is not counted against the repairing department.

    Repair Downtime : fault -> work sent for approval (minus earlier approval waits)
    Approval Wait   : sent for approval -> approved (all rounds)
    Total           : fault -> approved
    Work not done yet (Not Started / In Progress / Rework Required): repair is still running "(open)".
    """
    r.downtime = r.approval_wait = r.total_time = ""
    if not r.fault_date:
        return
    fault = get_datetime(f"{r.fault_date} {r.fault_time or '00:00:00'}")
    now = now_datetime()
    ok = get_datetime(f"{r.ok_date} {r.ok_time or '00:00:00'}") if r.ok_date else None
    wait_closed = flt(r.approval_wait_hours)

    if r.status in WORK_DONE and ok:
        repair = flt(r.downtime_hours)
        if not repair:
            # records from before stage tracking
            repair = max(time_diff_in_hours(ok, fault) - wait_closed, 0)
        r.downtime = dhm(repair)

        if r.status == "Pending Approval":
            since = get_datetime(r.pending_since) if r.pending_since else ok
            r.approval_wait = dhm(wait_closed + max(time_diff_in_hours(now, since), 0), " (waiting)")
            r.total_time = dhm(time_diff_in_hours(now, fault), " (open)")
        else:
            approved = get_datetime(r.approved_on) if r.approved_on else None
            total = flt(r.total_hours) or (time_diff_in_hours(approved, fault) if approved else 0)
            wait = wait_closed or (max(time_diff_in_hours(approved, ok), 0) if approved else 0)
            r.approval_wait = dhm(wait)
            r.total_time = dhm(total) if total else ""
    else:
        # Repair still running; earlier approval waits (rework rounds) are not the department's time
        r.downtime = dhm(max(time_diff_in_hours(now, fault) - wait_closed, 0), " (open)")
        if wait_closed:
            r.approval_wait = dhm(wait_closed)
        r.total_time = dhm(time_diff_in_hours(now, fault), " (open)")
