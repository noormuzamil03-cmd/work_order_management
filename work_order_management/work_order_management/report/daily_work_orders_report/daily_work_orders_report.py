# Daily Work Orders Report
#
# Har work order ka waqt teen hisson mein:
#   Repair Time   : fault -> kaam approval ke liye bheja (department ka waqt; pehle ke approval waits minus)
#   Approval Wait : approval ke liye bheja -> approve hua (approver ka waqt, sab rounds)
#   Total         : fault -> approve
# Jo kaam abhi chal raha hai us ka waqt "abhi tak" ginta hai (open / waiting).
#
# Screen par: summary, department chart, detail. Print (.html) mein department performance,
# 24 ghante se purane exceptions aur detail register.

import frappe
from frappe import _
from frappe.utils import flt, get_datetime, now_datetime, time_diff_in_hours

from work_order_management.permissions import slip_condition_for

WORK_DONE = ("Pending Approval", "Completed")
OPEN_STATUSES = ("Not Started", "In Progress", "Rework Required")


def execute(filters=None):
    filters = frappe._dict(filters or {})
    if filters.from_date and filters.to_date and filters.from_date > filters.to_date:
        frappe.throw(_("From Date cannot be after To Date"))

    data = get_data(filters)
    return get_columns(), data, None, get_chart(data), get_summary(data)


# ---------------------------------------------------------------- columns

def get_columns():
    return [
        {"label": _("Work Order"), "fieldname": "work_order", "fieldtype": "Link", "options": "Work Order Slip", "width": 115},
        {"label": _("Priority"), "fieldname": "priority", "fieldtype": "Data", "width": 95},
        {"label": _("Machine"), "fieldname": "machine_name", "fieldtype": "Data", "width": 150},
        {"label": _("Fault At"), "fieldname": "fault_at", "fieldtype": "Datetime", "width": 150},
        {"label": _("Work Done At"), "fieldname": "ok_at", "fieldtype": "Datetime", "width": 150},
        {"label": _("Repair Time"), "fieldname": "downtime", "fieldtype": "Data", "width": 135},
        {"label": _("Approval Wait"), "fieldname": "approval_wait", "fieldtype": "Data", "width": 135},
        {"label": _("Total Time"), "fieldname": "total_time", "fieldtype": "Data", "width": 135},
        {"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 140},
        {"label": _("Rework"), "fieldname": "rework_count", "fieldtype": "Int", "width": 70},
        {"label": _("Receiving Department"), "fieldname": "receiving_department", "fieldtype": "Link", "options": "Department", "width": 160},
        {"label": _("Issuing Department"), "fieldname": "issuing_department", "fieldtype": "Link", "options": "Department", "width": 160},
        {"label": _("Fault Description"), "fieldname": "fault_description", "fieldtype": "Data", "width": 240},
        {"label": _("Remarks"), "fieldname": "remarks", "fieldtype": "Data", "width": 200},
        {"label": _("Done By"), "fieldname": "completed_by_names", "fieldtype": "Data", "width": 170},
        {"label": _("Approved By"), "fieldname": "approved_by_name", "fieldtype": "Data", "width": 140},
        {"label": _("Type"), "fieldname": "complaint_type", "fieldtype": "Data", "width": 85},
        {"label": _("Shift"), "fieldname": "shift", "fieldtype": "Link", "options": "Shift Type", "width": 100},
        {"label": _("Reference"), "fieldname": "reference_no", "fieldtype": "Data", "width": 100},
    ]


# ---------------------------------------------------------------- data

def get_data(filters):
    conditions = ["s.docstatus = 1"]
    params = {}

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
        conditions.append("IFNULL(s.work_status, '') NOT IN ('Completed', 'Pending Approval')")
    elif filters.status == "Not Completed":
        conditions.append("IFNULL(s.work_status, '') != 'Completed'")
    elif filters.status:
        conditions.append("s.work_status = %(status)s")
        params["status"] = filters.status

    for key, col in (("receiving_department", "s.assigned_department"),
                     ("issuing_department", "s.requesting_department")):
        if filters.get(key):
            conditions.append(f"{col} = %({key})s")
            params[key] = filters.get(key)
    if filters.priority:
        conditions.append("s.priority = %(priority)s")
        params["priority"] = filters.priority

    rows = frappe.db.sql(
        f"""
        SELECT
            s.name AS work_order, s.reference_no, s.priority, s.machine_name,
            s.date AS fault_date, s.time AS fault_time, s.shift,
            s.requesting_department AS issuing_department,
            s.assigned_department AS receiving_department,
            s.defect_description AS fault_description, s.work_status AS status,
            c.completion_date AS ok_date, c.completion_time AS ok_time,
            c.remarks, c.complaint_type, c.approved_by,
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

    names = {}
    for r in rows:
        r.status = r.status or "Not Started"
        r.priority = r.priority or "Normal"
        r.rework_count = r.rework_count or 0
        r.fault_at = dt(r.fault_date, r.fault_time)
        r.ok_at = dt(r.ok_date, r.ok_time) if r.status in WORK_DONE else None
        if r.approved_by:
            if r.approved_by not in names:
                names[r.approved_by] = frappe.utils.get_fullname(r.approved_by)
            r.approved_by_name = names[r.approved_by]
        set_times(r)
        for k in ("ok_date", "ok_time", "downtime_hours", "approval_wait_hours", "total_hours",
                  "pending_since", "approved_on", "approved_by"):
            r.pop(k, None)
    return rows


def dt(d, t):
    if not d:
        return None
    return get_datetime(f"{d} {t or '00:00:00'}").replace(microsecond=0)


def human(hours, suffix=""):
    """Hours -> '1d 18h 50m' (manager ke liye seedha parhne wala)."""
    if hours is None:
        return ""
    minutes = int(round(max(flt(hours), 0) * 60))
    d, rest = divmod(minutes, 1440)
    h, m = divmod(rest, 60)
    text = f"{d}d {h}h {m:02d}m" if d else (f"{h}h {m:02d}m" if h else f"{m}m")
    return text + suffix


def set_times(r):
    r.downtime = r.approval_wait = r.total_time = ""
    r.repair_h = r.wait_h = r.total_h = None
    r.stage = ""  # repair_open / waiting / done
    if not r.fault_at:
        return
    now = now_datetime()
    fault, ok = r.fault_at, r.ok_at
    wait_closed = flt(r.approval_wait_hours)

    if r.status in WORK_DONE and ok:
        repair = flt(r.downtime_hours) or max(time_diff_in_hours(ok, fault) - wait_closed, 0)
        r.repair_h = round(repair, 2)
        r.downtime = human(repair)
        if r.status == "Pending Approval":
            since = get_datetime(r.pending_since) if r.pending_since else ok
            wait = wait_closed + max(time_diff_in_hours(now, since), 0)
            total = time_diff_in_hours(now, fault)
            r.wait_h, r.total_h, r.stage = round(wait, 2), round(total, 2), "waiting"
            r.approval_wait = human(wait, " · waiting")
            r.total_time = human(total, " · running")
        else:
            approved = get_datetime(r.approved_on) if r.approved_on else None
            total = flt(r.total_hours) or (time_diff_in_hours(approved, fault) if approved else 0)
            wait = wait_closed or (max(time_diff_in_hours(approved, ok), 0) if approved else 0)
            r.wait_h, r.total_h, r.stage = round(wait, 2), round(total, 2) if total else None, "done"
            r.approval_wait = human(wait)
            r.total_time = human(total) if total else ""
    else:
        repair = max(time_diff_in_hours(now, fault) - wait_closed, 0)
        total = time_diff_in_hours(now, fault)
        r.repair_h, r.total_h, r.stage = round(repair, 2), round(total, 2), "repair_open"
        r.downtime = human(repair, " · open")
        if wait_closed:
            r.wait_h = round(wait_closed, 2)
            r.approval_wait = human(wait_closed)
        r.total_time = human(total, " · running")


# ---------------------------------------------------------------- summary + chart

def short(d):
    return str(d).rsplit(" - ", 1)[0] if d else _("Not set")


def get_summary(data):
    total = len(data)
    completed = [r for r in data if r.status == "Completed"]
    awaiting = [r for r in data if r.status == "Pending Approval"]
    open_ = [r for r in data if r.status in OPEN_STATUSES]
    done = [r for r in data if r.status in WORK_DONE and r.repair_h is not None]
    rework = sum(r.rework_count or 0 for r in data)
    repeated = sum(1 for r in data if r.complaint_type == "Repeated")
    avg_repair = sum(r.repair_h for r in done) / len(done) if done else None
    waits = [r.wait_h for r in completed if r.wait_h is not None]
    avg_wait = sum(waits) / len(waits) if waits else None

    return [
        {"value": total, "label": _("Total Work Orders"), "datatype": "Int", "indicator": "Blue"},
        {"value": len(completed), "label": _("Completed"), "datatype": "Int", "indicator": "Green"},
        {"value": len(awaiting), "label": _("Awaiting Approval"), "datatype": "Int", "indicator": "Orange"},
        {"value": len(open_), "label": _("Open (Repair Pending)"), "datatype": "Int", "indicator": "Red"},
        {"value": human(avg_repair) if avg_repair is not None else "–", "label": _("Avg Repair Time"), "datatype": "Data", "indicator": "Blue"},
        {"value": human(avg_wait) if avg_wait is not None else "–", "label": _("Avg Approval Wait"), "datatype": "Data", "indicator": "Orange"},
        {"value": rework, "label": _("Sent Back for Rework"), "datatype": "Int", "indicator": "Red" if rework else "Gray"},
        {"value": repeated, "label": _("Repeated Complaints"), "datatype": "Int", "indicator": "Red" if repeated else "Gray"},
    ]


def get_chart(data):
    """Receiving department: kitne work orders kis haal mein (stacked)."""
    if not data:
        return None
    depts = {}
    for r in data:
        d = depts.setdefault(short(r.receiving_department), {"Completed": 0, "Pending Approval": 0, "Open": 0})
        d[r.status if r.status in WORK_DONE else "Open"] += 1
    labels = sorted(depts, key=lambda k: -sum(depts[k].values()))[:12]
    return {
        "data": {
            "labels": labels,
            "datasets": [
                {"name": _("Completed"), "values": [depts[k]["Completed"] for k in labels]},
                {"name": _("Awaiting Approval"), "values": [depts[k]["Pending Approval"] for k in labels]},
                {"name": _("Open"), "values": [depts[k]["Open"] for k in labels]},
            ],
        },
        "type": "bar",
        "barOptions": {"stacked": 1},
        "colors": ["#22c55e", "#f59e0b", "#ef4444"],
        "height": 240,
    }
