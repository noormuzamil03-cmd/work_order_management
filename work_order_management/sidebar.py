# Sidebar layout: "Work Order Management" as a parent with two child workspaces,
# the same way ERPNext shows Accounting > Payables / Receivables.
#
#   Work Order Management
#     ├─ Work Orders    (a synced copy of the Work Order Management page)
#     └─ Work Permits   (Work Permit + HSE Register)
#
# Only the sidebar placement changes; no doctype, report or page content is modified.
#   bench --site <site> execute work_order_management.sidebar.build
# (also called at the end of workspace_v2.build)

import frappe

PARENT = "Work Order Management"
WORK_ORDERS = "Work Orders"
WORK_PERMITS = "Work Permits"
TABLES = ("links", "shortcuts", "charts", "number_cards", "quick_lists", "custom_blocks", "roles")
SKIP = {"name", "parent", "parentfield", "parenttype", "idx", "owner", "creation", "modified",
        "modified_by", "docstatus", "doctype"}


def _rows(doc, table):
    return [{k: v for k, v in r.as_dict().items() if k not in SKIP} for r in doc.get(table) or []]


def _sync_work_orders(parent):
    """Child page 'Work Orders' = same content, shortcuts, links and blocks as the parent."""
    if frappe.db.exists("Workspace", WORK_ORDERS):
        ws = frappe.get_doc("Workspace", WORK_ORDERS)
        if ws.module and ws.module != parent.module:
            frappe.throw(f"A workspace named '{WORK_ORDERS}' already exists in module {ws.module}.")
    else:
        ws = frappe.new_doc("Workspace")
        ws.name = ws.label = ws.title = WORK_ORDERS
    ws.update({
        "module": parent.module, "public": 1, "is_hidden": 0, "for_user": "",
        "parent_page": PARENT, "icon": "tool", "content": parent.content,
        "sequence_id": (parent.sequence_id or 0) + 0.1,
    })
    for t in TABLES:
        ws.set(t, _rows(parent, t))
    ws.insert(ignore_permissions=True) if ws.is_new() else ws.save(ignore_permissions=True)


def build():
    if not frappe.db.exists("Workspace", PARENT):
        print(f"Workspace '{PARENT}' not found; run workspace_v2.build first.")
        return
    parent = frappe.get_doc("Workspace", PARENT)
    if parent.parent_page:
        frappe.db.set_value("Workspace", PARENT, "parent_page", "")

    _sync_work_orders(parent)

    if frappe.db.exists("Workspace", WORK_PERMITS):
        frappe.db.set_value("Workspace", WORK_PERMITS, {
            "parent_page": PARENT, "public": 1, "sequence_id": (parent.sequence_id or 0) + 0.2,
        })

    frappe.db.commit()
    frappe.clear_cache()
    print(f"Sidebar ready: {PARENT} > {WORK_ORDERS}, {WORK_PERMITS}")
