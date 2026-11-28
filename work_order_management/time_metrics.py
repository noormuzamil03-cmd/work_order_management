# Copyright (c) 2026, ATS Synthetic
"""Purane Work Order Completions ke liye Repair / Approval Wait / Total / Rework Count bharna.

Sirf zaroorat ho to chalayein (pehle dry run):
    bench --site <site> execute work_order_management.time_metrics.backfill --kwargs "{'dry_run': 1}"
    bench --site <site> execute work_order_management.time_metrics.backfill --kwargs "{'dry_run': 0}"

Approval Wait = Approved On - (aakhri dafa) Send for Approval ka waqt (Completion Date/Time)
Rework Count  = Version history mein "Pending Approval -> Rework Required" kitni dafa hua
Purane records mein pehle rounds ka intezar alag se record nahi tha, is liye rework wale records
mein Approval Wait sirf aakhri round ka hota hai (Repair Time mein pehle rounds ka intezar shamil reh sakta hai).
"""

import json

import frappe
from frappe.utils import flt, get_datetime, time_diff_in_hours

COMPLETION = "Work Order Completion"


def rework_count(name):
    n = 0
    for v in frappe.get_all("Version", filters={"ref_doctype": COMPLETION, "docname": name}, pluck="data"):
        try:
            data = json.loads(v or "{}")
        except Exception:
            continue
        for ch in data.get("changed") or []:
            if len(ch) >= 3 and ch[0] == "workflow_state" and ch[1] == "Pending Approval" and ch[2] == "Rework Required":
                n += 1
    return n


def backfill(dry_run=1):
    dry_run = int(dry_run)
    rows = frappe.db.sql(
        """select c.name, c.completion_date, c.completion_time, c.approved_on, c.docstatus,
                  c.downtime_hours, c.approval_wait_hours, c.total_hours, c.rework_count,
                  s.date as slip_date, s.time as slip_time
           from `tabWork Order Completion` c
           join `tabWork Order Slip` s on s.name = c.work_order_slip
           where c.docstatus = 1 and c.approved_on is not null and c.completion_date is not null""",
        as_dict=True,
    )
    changed = 0
    for r in rows:
        slip_dt = get_datetime(f"{r.slip_date} {r.slip_time or '00:00:00'}")
        ok_dt = get_datetime(f"{r.completion_date} {r.completion_time or '00:00:00'}")
        appr = get_datetime(r.approved_on)
        values = {
            "downtime_hours": round(max(time_diff_in_hours(ok_dt, slip_dt), 0), 2),
            "approval_wait_hours": round(max(time_diff_in_hours(appr, ok_dt), 0), 2),
            "total_hours": round(max(time_diff_in_hours(appr, slip_dt), 0), 2),
            "rework_count": rework_count(r.name),
        }
        if all(flt(r.get(k)) == flt(v) for k, v in values.items()):
            continue
        changed += 1
        print(f"{r.name}: repair {values['downtime_hours']} h | wait {values['approval_wait_hours']} h | "
              f"total {values['total_hours']} h | rework {values['rework_count']}")
        if not dry_run:
            frappe.db.set_value(COMPLETION, r.name, values, update_modified=False)
    if not dry_run:
        frappe.db.commit()
    print(f"\n{'DRY RUN - kuch save nahi hua. ' if dry_run else ''}Records: {len(rows)}, badlenge/badle: {changed}")
