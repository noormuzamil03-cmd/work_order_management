# Work Permit Report: list of Work Permits with colour, department, issued to, timing and status

import frappe
from frappe.utils import add_to_date, getdate, nowdate


def short_dept(name):
    return str(name).rsplit(" - ", 1)[0] if name else ""


def hhmm(t):
    return str(t).zfill(8)[:5] if t else ""


def human(minutes):
    if minutes is None:
        return ""
    m = int(minutes)
    return f"{m // 1440}d {m % 1440 // 60}h" if m >= 1440 else (f"{m // 60}h {m % 60:02d}m" if m >= 60 else f"{m}m")


def execute(filters=None):
    from work_order_management import permit_workflow as wf
    from work_order_management.work_order_management.doctype.work_permit.work_permit import is_expired

    filters = frappe._dict(filters or {})
    from_date = getdate(filters.from_date or add_to_date(nowdate(), days=-30))
    to_date = getdate(filters.to_date or nowdate())

    flt = {"permit_date": ["between", [from_date, to_date]]}
    for f in ("department", "receiver_department", "permit_color", "permit_issued_to", "site_supervisor"):
        if filters.get(f):
            flt[f] = filters.get(f)
    step = filters.get("step")
    if step in ("Open", "Expired"):
        flt["workflow_state"] = ["in", list(wf.OPEN_STATES)]
    elif step:
        flt["workflow_state"] = step

    permits = frappe.get_list(
        "Work Permit",
        filters=flt,
        fields=["name", "creation", "permit_date", "permit_no", "reference_no", "permit_color", "department",
                "permit_issued_to", "permit_issued_to_name", "receiver_department", "hse_area",
                "valid_from", "valid_until", "valid_day", "valid_until_work_complete", "workflow_state",
                "valid_from_date", "valid_until_date",
                "site_supervisor_name", "work_status", "possible_hazards", "tag_it", "tag_ft", "tag_lt",
                "issued_on", "closed_on"],
        order_by="permit_date desc, creation desc",
        limit_page_length=0,
    )

    data = []
    for p in permits:
        if p.valid_until_work_complete:
            validity = "Until work complete"
        else:
            def dt(d, t):
                return " ".join(x for x in ((d.strftime("%d-%m") if d else ""), hhmm(t)) if x)

            validity = " - ".join(x for x in (dt(p.valid_from_date, p.valid_from), dt(p.valid_until_date, p.valid_until)) if x)
            if p.valid_day:
                validity = (validity + " (" + p.valid_day + ")").strip()
        state = p.workflow_state or wf.DRAFT
        expired = is_expired(p)
        if step == "Expired" and not expired:
            continue
        minutes = None
        if p.issued_on and p.closed_on:
            minutes = max(0, (p.closed_on - p.issued_on).total_seconds() // 60)
        data.append(
            {
                "name": p.name,
                "date": p.permit_date or getdate(p.creation),
                "permit_no": p.permit_no or p.reference_no,
                "permit_color": p.permit_color,
                "area": p.hse_area,
                "department": short_dept(p.department),
                "issued_to": p.permit_issued_to_name or p.permit_issued_to,
                "receiver_department": short_dept(p.receiver_department),
                "validity": validity,
                "supervisor": p.site_supervisor_name,
                "hazards": (p.possible_hazards or "").replace("\n", " ")[:120],
                "status": "Expired" if expired else state,
                "result": p.work_status or "",
                "tag_it": hhmm(p.tag_it),
                "tag_ft": hhmm(p.tag_ft),
                "tag_lt": hhmm(p.tag_lt),
                "turnaround": human(minutes),
                "_minutes": minutes,
            }
        )

    def count(key, val):
        return len([d for d in data if d[key] == val])

    done = [d["_minutes"] for d in data if d["_minutes"] is not None]
    open_n = len([d for d in data if d["status"] in wf.OPEN_STATES or d["status"] == "Expired"])
    summary = [
        {"label": "Total Permits", "value": len(data), "datatype": "Int", "indicator": "blue"},
        {"label": "Open", "value": open_n, "datatype": "Int", "indicator": "orange"},
        {"label": "Expired", "value": count("status", "Expired"), "datatype": "Int", "indicator": "red"},
        {"label": "Closed", "value": count("status", wf.CLOSED), "datatype": "Int", "indicator": "green"},
        {"label": "Cancelled", "value": count("status", wf.CANCELLED), "datatype": "Int", "indicator": "gray"},
        {"label": "Red permits", "value": count("permit_color", "Red"), "datatype": "Int", "indicator": "red"},
        {"label": "Avg issue → close", "value": human(sum(done) / len(done)) if done else "-", "datatype": "Data",
         "indicator": "blue"},
    ]
    for d in data:
        d.pop("_minutes", None)
    return get_columns(), data, None, None, summary


def get_columns():
    return [
        {"label": "Work Permit", "fieldname": "name", "fieldtype": "Link", "options": "Work Permit", "width": 120},
        {"label": "Date", "fieldname": "date", "fieldtype": "Date", "width": 100},
        {"label": "Permit No.", "fieldname": "permit_no", "fieldtype": "Data", "width": 100},
        {"label": "Colour", "fieldname": "permit_color", "fieldtype": "Data", "width": 90},
        {"label": "Area", "fieldname": "area", "fieldtype": "Data", "width": 90},
        {"label": "Department", "fieldname": "department", "fieldtype": "Data", "width": 150},
        {"label": "Issued To", "fieldname": "issued_to", "fieldtype": "Data", "width": 160},
        {"label": "Receiver Department", "fieldname": "receiver_department", "fieldtype": "Data", "width": 150},
        {"label": "Validity", "fieldname": "validity", "fieldtype": "Data", "width": 160},
        {"label": "Supervisor", "fieldname": "supervisor", "fieldtype": "Data", "width": 150},
        {"label": "Hazards", "fieldname": "hazards", "fieldtype": "Data", "width": 200},
        {"label": "Step", "fieldname": "status", "fieldtype": "Data", "width": 150},
        {"label": "Result", "fieldname": "result", "fieldtype": "Data", "width": 120},
        {"label": "IT", "fieldname": "tag_it", "fieldtype": "Data", "width": 65},
        {"label": "FT", "fieldname": "tag_ft", "fieldtype": "Data", "width": 65},
        {"label": "LT", "fieldname": "tag_lt", "fieldtype": "Data", "width": 65},
        {"label": "Issue → Close", "fieldname": "turnaround", "fieldtype": "Data", "width": 110},
    ]