# Copyright (c) 2026, ATS Synthetic
"""Work Order Slip: jis department ko slip assign ho, us department ke users ko
pata chale (bell notification) aur list mein un ke pending slips highlight hon."""

import frappe
from frappe import _
from frappe.utils import get_datetime, now_datetime, time_diff_in_hours

DOCTYPE = "Work Order Slip"
COMPLETION = "Work Order Completion"
AWAITING = "Pending Approval"
CONFIRMING = "Pending Confirmation"
# Department ke liye "pending" sirf woh jin par kaam abhi baqi hai.
# "Pending Confirmation" = kaam ho chuka, requesting department ke paas confirm ke liye
# "Pending Approval"     = kaam ho chuka, approver ke paas hai -> department ke khilaf nahi ginna.
DONE_STATUSES = ("Completed", AWAITING, CONFIRMING)


def department_tree(department):
    """Department + us ke saare child departments."""
    if not department:
        return []
    lr = frappe.db.get_value("Department", department, ["lft", "rgt"], as_dict=True)
    if not lr or not lr.lft:
        return [department]
    return frappe.get_all(
        "Department",
        filters={"lft": [">=", lr.lft], "rgt": ["<=", lr.rgt]},
        pluck="name",
    )


def department_users(department):
    """Department (aur child departments) ke Active employees ke enabled users."""
    depts = department_tree(department)
    if not depts:
        return []
    users = frappe.get_all(
        "Employee",
        filters={"department": ["in", depts], "status": "Active", "user_id": ["is", "set"]},
        pluck="user_id",
    )
    users = {u for u in users if u}
    if not users:
        return []
    return frappe.get_all("User", filters={"name": ["in", list(users)], "enabled": 1}, pluck="name")


def notify_department(doc, method=None):
    """doc_events hook: on_submit / on_update_after_submit."""
    if doc.docstatus != 1 or not doc.get("assigned_department"):
        return
    if method == "on_update_after_submit" and not doc.has_value_changed("assigned_department"):
        return

    users = [
        u
        for u in department_users(doc.assigned_department)
        if u != frappe.session.user and frappe.has_permission(DOCTYPE, "read", doc=doc, user=u)
    ]
    if not users:
        return

    priority = doc.get("priority") or "Normal"
    dept = (doc.assigned_department or "").rsplit(" - ", 1)[0]
    subject = _("{0} work order {1} assigned to {2}").format(
        f"<b>{priority}</b>", f"<b>{doc.name}</b>", frappe.bold(dept)
    )
    details = " · ".join(
        str(x) for x in (doc.get("machine_name"), doc.get("requesting_department")) if x
    )

    for user in users:
        frappe.get_doc(
            {
                "doctype": "Notification Log",
                "for_user": user,
                "from_user": frappe.session.user,
                "type": "Alert",
                "document_type": DOCTYPE,
                "document_name": doc.name,
                "subject": subject,
                "email_content": details,
            }
        ).insert(ignore_permissions=True)


@frappe.whitelist()
def get_my_pending() -> dict:
    """Logged-in user ke department(s) ko assigned, abhi tak complete na hue slips."""
    user = frappe.session.user
    own = [
        d
        for d in frappe.get_all(
            "Employee", filters={"user_id": user, "status": "Active"}, pluck="department"
        )
        if d
    ]
    depts = sorted({x for d in own for x in department_tree(d)})
    from work_order_management.requester_confirmation import get_my_confirmations

    conf = get_my_confirmations()
    to_confirm, to_confirm_total = conf["rows"], conf["total"]
    if not depts:
        return {"departments": [], "labels": [], "pending": [], "to_confirm": to_confirm,
                "to_confirm_total": to_confirm_total}

    pending = frappe.get_list(
        DOCTYPE,
        filters={
            "docstatus": 1,
            "assigned_department": ["in", depts],
            "work_status": ["not in", DONE_STATUSES],
        },
        fields=["name", "priority", "work_status", "machine_name", "assigned_department", "creation"],
        order_by="creation desc",
        limit_page_length=500,
    )
    awaiting = frappe.get_list(
        DOCTYPE,
        filters={"docstatus": 1, "assigned_department": ["in", depts], "work_status": AWAITING},
        fields=["name", "priority", "work_status", "machine_name", "assigned_department", "work_order_completion"],
        order_by="creation asc",
        limit_page_length=500,
    )
    add_waiting_since(awaiting)
    return {
        "departments": depts,
        "labels": [d.rsplit(" - ", 1)[0] for d in own],
        "pending": pending,
        "awaiting": awaiting,
        "to_confirm": to_confirm,
        "to_confirm_total": to_confirm_total,
    }


def add_waiting_since(slips):
    """Har slip mein 'waiting_since' (kaam kab approval ke liye bheja) aur 'waiting_hours'."""
    names = [s.work_order_completion for s in slips if s.get("work_order_completion")]
    info = {}
    if names:
        for c in frappe.get_all(
            COMPLETION,
            filters={"name": ["in", names]},
            fields=["name", "pending_since", "completion_date", "completion_time"],
        ):
            since = c.pending_since or (
                get_datetime(f"{c.completion_date} {c.completion_time or '00:00:00'}") if c.completion_date else None
            )
            info[c.name] = since
    now = now_datetime()
    for s in slips:
        since = info.get(s.get("work_order_completion"))
        s["waiting_since"] = since
        s["waiting_hours"] = round(max(time_diff_in_hours(now, since), 0), 1) if since else None


@frappe.whitelist()
def get_department_overview() -> dict:
    """Har assigned department ke open slips: kaam baqi (pending) aur approval ka intezar (awaiting).
    Sirf woh jo user ko dekhne ki permission hai."""
    rows = frappe.get_list(
        DOCTYPE,
        filters={"docstatus": 1, "work_status": ["!=", "Completed"]},
        fields=["assigned_department", "priority", "work_status", "count(name) as count"],
        group_by="assigned_department, priority, work_status",
        order_by="assigned_department asc",
        limit_page_length=0,
    )
    out = {}
    for r in rows:
        dept = r.assigned_department or "Not set"
        d = out.setdefault(dept, {"department": dept, "label": dept.rsplit(" - ", 1)[0],
                                  "total": 0, "urgent": 0, "awaiting": 0})
        if r.work_status == AWAITING:
            d["awaiting"] += r.count
            continue
        if r.work_status == CONFIRMING:
            continue
        d["total"] += r.count
        if r.priority in ("Urgent", "Emergency"):
            d["urgent"] += r.count
    data = sorted(out.values(), key=lambda x: (-x["total"], -x["awaiting"], x["label"]))
    return {
        "departments": data,
        "total": sum(d["total"] for d in data),
        "awaiting": sum(d["awaiting"] for d in data),
    }


@frappe.whitelist()
def get_awaiting_approval() -> dict:
    """Woh slips jin ka kaam ho chuka aur approval ka intezar hai, sab se purani pehle."""
    slips = frappe.get_list(
        DOCTYPE,
        filters={"docstatus": 1, "work_status": AWAITING},
        fields=["name", "priority", "machine_name", "assigned_department", "work_order_completion"],
        limit_page_length=500,
    )
    add_waiting_since(slips)
    slips.sort(key=lambda s: -(s["waiting_hours"] or 0))
    return {"rows": slips, "total": len(slips)}


@frappe.whitelist()
def get_kpis() -> dict:
    """Workspace ke KPI tiles. Sab counts user ki permission ke hisaab se."""
    from frappe.utils import add_days, flt

    def count(filters):
        return len(frappe.get_list(DOCTYPE, filters=filters, pluck="name", limit_page_length=0))

    open_filters = {"docstatus": 1, "work_status": ["not in", DONE_STATUSES]}
    pending = count(open_filters)
    urgent = count(dict(open_filters, priority=["in", ["Urgent", "Emergency"]]))
    awaiting_rows = get_awaiting_approval()["rows"]

    since = add_days(now_datetime(), -30)
    done = frappe.get_list(
        COMPLETION,
        filters={"docstatus": 1, "approved_on": [">=", since]},
        fields=["downtime_hours", "approval_wait_hours", "total_hours", "confirmation_wait_hours", "confirmed_by"],
        limit_page_length=0,
    )
    n = len(done)
    confirmed = [r for r in done if r.confirmed_by]

    # Aaj / is mahine ki activity (header mein dikhti hai)
    from frappe.utils import get_first_day, getdate, nowdate

    today, month_start = getdate(nowdate()), get_first_day(nowdate())
    raised = frappe.get_list(DOCTYPE, filters={"docstatus": ["!=", 2], "date": [">=", month_start]},
                             pluck="date", limit_page_length=0)
    approved = frappe.get_list(COMPLETION, filters={"docstatus": 1, "approved_on": [">=", month_start]},
                               pluck="approved_on", limit_page_length=0)
    return {
        "raised_today": sum(1 for d in raised if d and getdate(d) == today),
        "raised_month": len(raised),
        "approved_today": sum(1 for d in approved if d and getdate(d) == today),
        "approved_month": len(approved),
        "pending": pending,
        "urgent": urgent,
        "awaiting": len(awaiting_rows),
        "oldest_wait": max((r["waiting_hours"] or 0 for r in awaiting_rows), default=None),
        "approved": n,
        "avg_repair": round(sum(flt(r.downtime_hours) for r in done) / n, 2) if n else None,
        "avg_wait": round(sum(flt(r.approval_wait_hours) for r in done) / n, 2) if n else None,
        "avg_confirm": round(sum(flt(r.confirmation_wait_hours) for r in confirmed) / len(confirmed), 2)
        if confirmed else None,
    }


@frappe.whitelist()
def get_flow_summary() -> dict:
    """Workspace flow: kitne work orders kis step par hain (user ki permission ke hisaab se)."""
    from frappe.utils import get_first_day, nowdate

    rows = frappe.get_list(
        DOCTYPE,
        filters={"docstatus": 1, "work_status": ["!=", "Completed"]},
        fields=["work_status", "count(name) as count"],
        group_by="work_status",
        limit_page_length=0,
    )
    status = {(r.work_status or "Not Started"): r.count for r in rows}
    month_start = get_first_day(nowdate())
    completed = len(frappe.get_list(COMPLETION, filters={"docstatus": 1, "approved_on": [">=", month_start]},
                                    pluck="name", limit_page_length=0))
    # saved but never submitted: not in any step above (shown apart so the numbers add up)
    drafts = len(frappe.get_list(DOCTYPE, filters={"docstatus": 0, "work_status": ["!=", "Completed"]},
                                 pluck="name", limit_page_length=0))
    return {"status": status, "completed_month": completed, "drafts": drafts}


@frappe.whitelist()
def get_awaiting_confirmation() -> dict:
    """Kaam ho chuka, requesting department ke confirm ka intezar. User ke apne pehle, phir sab se purane."""
    slips = frappe.get_list(
        DOCTYPE,
        filters={"docstatus": 1, "work_status": CONFIRMING},
        fields=["name", "priority", "machine_name", "assigned_department", "requesting_department",
                "work_order_completion"],
        limit_page_length=500,
    )
    names = [s.work_order_completion for s in slips if s.work_order_completion]
    info = {}
    if names:
        for c in frappe.get_all(COMPLETION, filters={"name": ["in", names]},
                                fields=["name", "confirmation_since", "confirm_users"]):
            info[c.name] = c
    user, now = frappe.session.user, now_datetime()
    for s in slips:
        c = info.get(s.work_order_completion) or frappe._dict()
        s["mine"] = f'"{user}"' in (c.confirm_users or "")
        s["waiting_hours"] = (round(max(time_diff_in_hours(now, c.confirmation_since), 0), 1)
                              if c.confirmation_since else None)
    slips.sort(key=lambda s: (not s["mine"], -(s["waiting_hours"] or 0)))
    return {"rows": slips, "total": len(slips), "mine": sum(1 for s in slips if s["mine"])}


@frappe.whitelist()
def get_oldest_pending() -> dict:
    """Sab se purane pending (kaam baqi) slips - un users ke liye jin ka department set nahi."""
    rows = frappe.get_list(
        DOCTYPE,
        filters={"docstatus": 1, "work_status": ["not in", DONE_STATUSES]},
        fields=["name", "priority", "work_status", "machine_name", "assigned_department", "creation"],
        order_by="creation asc",
        limit_page_length=7,
    )
    return {"rows": rows}


AGE_BUCKETS = (("lt1", 0, 24), ("d1_3", 24, 72), ("d3_7", 72, 168), ("gt7", 168, None))
STATUS_ORDER = ("Not Started", "In Progress", "Rework Required", AWAITING)
PRIORITY_RANK = {"Emergency": 0, "Urgent": 1, "Normal": 2}


@frappe.whitelist()
def get_department_snapshot(department: str | None = None) -> dict:
    """Ek department (ya user ke apne departments, ya sab) ki open work orders ka khulasa:
    status breakdown, umar (aging), urgent, aur sab se pehle dekhne wale slips.
    Sirf woh slips jo user ko dekhne ki permission hai."""
    own = [
        d for d in frappe.get_all(
            "Employee", filters={"user_id": frappe.session.user, "status": "Active"}, pluck="department"
        ) if d
    ]
    if department == "__all__":
        depts, label, scope = None, _("Whole factory"), "all"
    elif department:
        depts, label, scope = department_tree(department), department.rsplit(" - ", 1)[0], "dept"
    elif own:
        depts = sorted({x for d in own for x in department_tree(d)})
        label, scope = ", ".join(d.rsplit(" - ", 1)[0] for d in own), "mine"
    else:
        depts, label, scope = None, _("Whole factory"), "all"

    filters = {"docstatus": 1, "work_status": ["!=", "Completed"]}
    if depts:
        filters["assigned_department"] = ["in", depts]
    rows = frappe.get_list(
        DOCTYPE,
        filters=filters,
        fields=["name", "priority", "work_status", "machine_name", "assigned_department", "creation",
                "work_order_completion"],
        limit_page_length=0,
    )

    now = now_datetime()
    status = {s: 0 for s in STATUS_ORDER}
    ages = {k: 0 for k, _a, _b in AGE_BUCKETS}
    urgent = 0
    pending_rows = []
    awaiting_rows = []
    for r in rows:
        st = r.work_status or "Not Started"
        status[st] = status.get(st, 0) + 1
        if st == AWAITING:
            awaiting_rows.append(r)
            continue
        if st == CONFIRMING:
            continue
        r["age_hours"] = round(max(time_diff_in_hours(now, r.creation), 0), 1)
        for key, lo, hi in AGE_BUCKETS:
            if r.age_hours >= lo and (hi is None or r.age_hours < hi):
                ages[key] += 1
                break
        if r.priority in ("Urgent", "Emergency"):
            urgent += 1
        pending_rows.append(r)

    add_waiting_since(awaiting_rows)
    pending_rows.sort(key=lambda r: (PRIORITY_RANK.get(r.priority, 3), -r.age_hours))
    return {
        "scope": scope,
        "label": label,
        "departments": depts or [],
        "own": own,
        "pending": len(pending_rows),
        "urgent": urgent,
        "awaiting": len(awaiting_rows),
        "oldest_wait": max((r["waiting_hours"] or 0 for r in awaiting_rows), default=None),
        "confirming": status.get(CONFIRMING, 0),
        "status": status,
        "ages": ages,
        "attention": pending_rows[:6],
    }


# ---------------- Work Permits (workspace) ----------------

@frappe.whitelist()
def get_permit_summary() -> dict:
    """For the workspace: permit count per step (respecting user permissions)."""
    from work_order_management import permit_workflow as wf
    from work_order_management.work_order_management.doctype.work_permit.work_permit import is_expired

    if not frappe.has_permission("Work Permit", "read"):
        return {"allowed": False}
    rows = frappe.get_list(
        "Work Permit",
        filters={"workflow_state": ["not in", [wf.CLOSED, wf.CANCELLED]]},
        fields=["name", "workflow_state", "permit_date", "valid_from", "valid_until", "valid_until_work_complete",
                "valid_from_date", "valid_until_date"],
        limit_page_length=0,
    )
    counts = {s: 0 for s in wf.OPEN_STATES}
    expired = []
    for r in rows:
        st = r.workflow_state or wf.DRAFT
        counts[st] = counts.get(st, 0) + 1
        if is_expired(r):
            expired.append(r.name)

    waiting_registers = []
    if frappe.has_permission("HSE Register", "read"):
        regs = frappe.get_list("HSE Register", filters={"status": "Pending"}, pluck="name", limit_page_length=500)
        if regs:
            with_permit = set(frappe.get_all("Work Permit", filters={"hse_register": ["in", regs]}, pluck="hse_register"))
            waiting_registers = [r for r in regs if r not in with_permit]

    month_start = frappe.utils.get_first_day(frappe.utils.nowdate())
    closed_month = len(frappe.get_list(
        "Work Permit", filters={"workflow_state": wf.CLOSED, "closed_on": [">=", month_start]}, pluck="name",
        limit_page_length=0))
    return {
        "allowed": True,
        "counts": counts,
        "expired": expired,
        "waiting_registers": waiting_registers,
        "closed_month": closed_month,
    }


DEPT_COUNT_FIELDS = {DOCTYPE: ("assigned_department", "requesting_department"),
                     COMPLETION: ("assigned_department", "requesting_department")}
# the status each department's count is split by (the small bar in the strip)
DEPT_BREAKDOWN = {DOCTYPE: "work_status", COMPLETION: "workflow_state"}


@frappe.whitelist()
def department_counts(doctype: str, field: str, filters: str | None = None) -> list:
    """List view strip: how many records of the current list (its filters, the user's permissions) each
    department has, split by status, with its urgent / emergency count and the department's parents (a list
    filter 'descendants of' a department also counts its sub-departments).
    The filter on `field` itself is left out, so every department stays visible."""
    if field not in DEPT_COUNT_FIELDS.get(doctype, ()):
        frappe.throw(_("Not allowed"))
    flt = frappe.parse_json(filters) if filters else []
    if isinstance(flt, dict):
        flt = [[doctype, k, "=", v] if not isinstance(v, (list, tuple)) else [doctype, k, v[0], v[1]]
               for k, v in flt.items()]
    flt = [f for f in (flt or []) if not (isinstance(f, (list, tuple)) and len(f) >= 3
                                          and (f[1] if len(f) >= 4 else f[0]) == field)]
    meta = frappe.get_meta(doctype)
    split = DEPT_BREAKDOWN.get(doctype)
    split = split if split and meta.has_field(split) else None
    fields = [f"{field} as name", "count(name) as count"] + ([f"{split} as part"] if split else [])
    group = f"{field}, {split}" if split else field
    out = {}
    for r in frappe.get_list(doctype, filters=flt, fields=fields, group_by=group, limit_page_length=0):
        d = out.setdefault(r.name or "", {"name": r.name or "", "count": 0, "parts": {}, "urgent": 0})
        d["count"] += r.count
        if split:
            key = r.part or "Not set"
            d["parts"][key] = d["parts"].get(key, 0) + r.count
    if meta.has_field("priority"):
        for r in frappe.get_list(doctype, filters=flt + [[doctype, "priority", "in", ["Urgent", "Emergency"]]],
                                 fields=[f"{field} as name", "count(name) as count"], group_by=field,
                                 limit_page_length=0):
            if (r.name or "") in out:
                out[r.name or ""]["urgent"] = r.count
    # parents of each department (for 'descendants of (inclusive)' filters)
    names = [n for n in out if n]
    if names:
        tree = {d.name: d for d in frappe.get_all("Department", filters={"name": ["in", names]},
                                                  fields=["name", "lft", "rgt"])}
        for n in names:
            t = tree.get(n)
            out[n]["ancestors"] = frappe.get_all(
                "Department", filters={"lft": ["<", t.lft], "rgt": [">", t.rgt]}, pluck="name") if t else []
    return sorted(out.values(), key=lambda r: (-r["count"], r["name"]))
