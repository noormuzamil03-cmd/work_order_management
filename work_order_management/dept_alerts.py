# Copyright (c) 2026, ATS Synthetic
"""Work Order Slip: jis department ko slip assign ho, us department ke users ko
pata chale (bell notification) aur list mein un ke pending slips highlight hon."""

import frappe
from frappe import _

DOCTYPE = "Work Order Slip"
DONE_STATUSES = ("Completed",)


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
    if not depts:
        return {"departments": [], "labels": [], "pending": []}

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
    return {
        "departments": depts,
        "labels": [d.rsplit(" - ", 1)[0] for d in own],
        "pending": pending,
    }


@frappe.whitelist()
def get_department_overview() -> dict:
    """Pending (submitted, not completed) slips per assigned department,
    sirf woh jo user ko dekhne ki permission hai."""
    rows = frappe.get_list(
        DOCTYPE,
        filters={"docstatus": 1, "work_status": ["not in", DONE_STATUSES]},
        fields=["assigned_department", "priority", "count(name) as count"],
        group_by="assigned_department, priority",
        order_by="assigned_department asc",
        limit_page_length=0,
    )
    out = {}
    for r in rows:
        dept = r.assigned_department or "Not set"
        d = out.setdefault(dept, {"department": dept, "label": dept.rsplit(" - ", 1)[0], "total": 0, "urgent": 0})
        d["total"] += r.count
        if r.priority in ("Urgent", "Emergency"):
            d["urgent"] += r.count
    data = sorted(out.values(), key=lambda x: (-x["total"], x["label"]))
    return {"departments": data, "total": sum(d["total"] for d in data)}