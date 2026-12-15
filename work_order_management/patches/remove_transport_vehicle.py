import frappe


def execute():
    """Transport Vehicle list is no longer used: the Vehicle Repair Request reads vehicles
    from Employee → Company Benefits. Remove the list and the records copied into it."""
    if frappe.db.exists("DocType", "Transport Vehicle"):
        frappe.delete_doc("DocType", "Transport Vehicle", force=True, ignore_permissions=True, ignore_missing=True)
