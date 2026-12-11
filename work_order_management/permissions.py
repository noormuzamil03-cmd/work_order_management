import json

import frappe

# Only these see every Work Order Slip / Completion (Administrator always does)
FULL_ACCESS_ROLES = {"System Manager", "Work Order Approver"}

SLIP = "Work Order Slip"
COMPLETION = "Work Order Completion"


def has_full_access(user):
    if user == "Administrator":
        return True
    return bool(FULL_ACCESS_ROLES & set(frappe.get_roles(user)))


def _mine_sql(alias, user):
    """Created by the user, or assigned to the user (Assigned To)."""
    u = frappe.db.escape(user)
    like = frappe.db.escape(f'%"{user}"%')
    return f"({alias}.`owner` = {u} or {alias}.`_assign` like {like})"


# ---------------- Department visibility ----------------
# Submitted slips assigned to the user's department (or its sub-departments)
# are visible to that department's users, so they know what is pending.

def user_departments(user):
    """Departments of the user's active Employee record, including child departments.
    Cached per request."""
    cache = getattr(frappe.local, "wom_user_departments", None)
    if cache is None:
        cache = {}
        frappe.local.wom_user_departments = cache
    if user in cache:
        return cache[user]

    from work_order_management.dept_alerts import department_tree

    own = [
        d
        for d in frappe.get_all(
            "Employee", filters={"user_id": user, "status": "Active"}, pluck="department"
        )
        if d
    ]
    depts = sorted({x for d in own for x in department_tree(d)})
    cache[user] = depts
    return depts


def _dept_sql(alias, user):
    depts = user_departments(user)
    if not depts:
        return ""
    values = ", ".join(frappe.db.escape(d) for d in depts)
    return f"({alias}.`docstatus` = 1 and {alias}.`assigned_department` in ({values}))"


def _confirm_sql(alias, user):
    """Completions the user's department was asked to confirm (requesting department)."""
    like = frappe.db.escape(f'%"{user}"%')
    return f"{alias}.`confirm_users` like {like}"


def _visible_slip_sql(alias, user):
    """Own / assigned slips, plus submitted slips assigned to the user's department,
    plus slips whose work the user's department was asked to confirm."""
    conditions = [_mine_sql(alias, user)]
    dept = _dept_sql(alias, user)
    if dept:
        conditions.append(dept)
    conditions.append(
        f"{alias}.`name` in (select c.work_order_slip from `tabWork Order Completion` c "
        f"where {_confirm_sql('c', user)})"
    )
    return "(" + " or ".join(conditions) + ")"


def _is_confirmer(completion_name, user):
    if not completion_name:
        return False
    users = frappe.db.get_value(COMPLETION, completion_name, "confirm_users") or ""
    return f'"{user}"' in users


def _is_department_slip(doc, user):
    return (
        doc.get("docstatus") == 1
        and bool(doc.get("assigned_department"))
        and doc.get("assigned_department") in user_departments(user)
    )


def slip_condition_for(user, alias="`tabWork Order Slip`"):
    """Empty string means no restriction (also used by the Daily Work Orders Report)."""
    if has_full_access(user):
        return ""
    return _visible_slip_sql(alias, user)


# ---------------- Hooks: lists, reports, search ----------------
# Documents shared with a user (Share button) are added by Frappe automatically.

def slip_query(user=None):
    return slip_condition_for(user or frappe.session.user)


def completion_query(user=None):
    user = user or frappe.session.user
    if has_full_access(user):
        return ""
    alias = "`tabWork Order Completion`"
    # Own / assigned completions, plus completions of slips the user can see
    return (
        f"({_mine_sql(alias, user)} or {alias}.`work_order_slip` in "
        f"(select s.name from `tabWork Order Slip` s where {_visible_slip_sql('s', user)}))"
    )


# ---------------- Hooks: opening a single document ----------------

def _assigned_users(doc):
    try:
        return json.loads(doc.get("_assign") or "[]")
    except Exception:
        return []


def _is_shared(doctype, name, user):
    return bool(frappe.db.exists("DocShare", {"share_doctype": doctype, "share_name": name, "user": user}))


def _is_mine(doc, user):
    return doc.get("owner") == user or user in _assigned_users(doc) or _is_shared(doc.doctype, doc.name, user)


def slip_has_permission(doc, ptype=None, user=None):
    user = user or frappe.session.user
    if has_full_access(user) or doc.is_new():
        return None  # normal role permissions apply
    if _is_mine(doc, user) or _is_department_slip(doc, user):
        return None
    if _is_confirmer(doc.get("work_order_completion"), user):
        return None
    return False


def completion_has_permission(doc, ptype=None, user=None):
    user = user or frappe.session.user
    if has_full_access(user) or doc.is_new() or _is_mine(doc, user):
        return None
    if f'"{user}"' in (doc.get("confirm_users") or ""):
        return None
    slip_name = doc.get("work_order_slip")
    if slip_name and frappe.db.exists(SLIP, slip_name):
        slip = frappe.get_doc(SLIP, slip_name)
        if _is_mine(slip, user) or _is_department_slip(slip, user):
            return None
    return False


# ---------------- Employee search (Completed By / Received By) ----------------
# ERPNext's standard Employee search (employee_query) applies each user's
# User Permissions, so regular users could only find themselves.
# This search returns all Active employees, for Work Order Completion fields only.

@frappe.whitelist()
def employee_search(
    doctype: str,
    txt: str,
    searchfield: str,
    start: int = 0,
    page_len: int = 20,
    filters: dict | str | None = None,
) -> list:
    if not frappe.has_permission(COMPLETION, "read"):
        frappe.throw("Not permitted", frappe.PermissionError)

    txt = (txt or "").strip()
    return frappe.db.sql(
        """
        select name, employee_name, department
        from `tabEmployee`
        where status = 'Active'
            and (name like %(like)s or employee_name like %(like)s)
        order by
            case when name = %(txt)s then 0 when name like %(prefix)s then 1 else 2 end,
            employee_name
        limit %(start)s, %(page_len)s
        """,
        {
            "txt": txt,
            "like": f"%{txt}%",
            "prefix": f"{txt}%",
            "start": int(start or 0),
            "page_len": int(page_len or 20),
        },
    )

# ---------------- Work Permit / HSE Register ----------------
# HSE team (and System Manager) see everything. Other users: their own department's permits
# (production = department, receiver = receiver_department), apne banaye / assigned / shared.

PERMIT = "Work Permit"
REGISTER = "HSE Register"
PERMIT_FULL_ROLES = {"System Manager", "HSE User", "HR Manager"}


def has_permit_full_access(user):
    return user == "Administrator" or bool(PERMIT_FULL_ROLES & set(frappe.get_roles(user)))


def _in_list_sql(alias, field, values):
    return f"{alias}.`{field}` in ({', '.join(frappe.db.escape(v) for v in values)})"


def permit_query(user=None):
    user = user or frappe.session.user
    if has_permit_full_access(user):
        return ""
    alias = "`tabWork Permit`"
    conditions = [_mine_sql(alias, user)]
    depts = user_departments(user)
    if depts:
        conditions.append(_in_list_sql(alias, "department", depts))
        conditions.append(_in_list_sql(alias, "receiver_department", depts))
    return "(" + " or ".join(conditions) + ")"


def register_query(user=None):
    user = user or frappe.session.user
    if has_permit_full_access(user):
        return ""
    alias = "`tabHSE Register`"
    conditions = [_mine_sql(alias, user)]
    depts = user_departments(user)
    if depts:
        conditions.append(_in_list_sql(alias, "department", depts))
        # the receiver department can also see registers whose permit is with them
        conditions.append(
            f"{alias}.`name` in (select p.hse_register from `tabWork Permit` p where "
            f"{_in_list_sql('p', 'receiver_department', depts)})"
        )
    return "(" + " or ".join(conditions) + ")"


def permit_has_permission(doc, ptype=None, user=None):
    user = user or frappe.session.user
    if has_permit_full_access(user) or doc.is_new() or _is_mine(doc, user):
        return None
    depts = set(user_departments(user))
    if doc.get("department") in depts or doc.get("receiver_department") in depts:
        return None
    return False


def register_has_permission(doc, ptype=None, user=None):
    user = user or frappe.session.user
    if has_permit_full_access(user) or doc.is_new() or _is_mine(doc, user):
        return None
    depts = set(user_departments(user))
    if doc.get("department") in depts:
        return None
    if ptype in (None, "read", "print") and frappe.db.exists(
        PERMIT, {"hse_register": doc.name, "receiver_department": ["in", list(depts) or [""]]}
    ):
        return None
    return False
