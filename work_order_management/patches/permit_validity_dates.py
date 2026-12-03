# Purane Work Permits: From (date) = permit ki tareekh (Until date khaali rehti hai, purana hisaab chalta hai)
import frappe


def execute():
    frappe.reload_doc("work_order_management", "doctype", "work_permit")
    frappe.db.sql(
        """update `tabWork Permit` set valid_from_date = ifnull(permit_date, date(creation))
           where valid_from_date is null"""
    )
