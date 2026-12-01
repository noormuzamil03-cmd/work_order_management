# Purane Work Permits / HSE Registers ko naye workflow mein lana (sirf aik dafa, migrate par).
#   - permit_date = banne ki tareekh; Reference No = wohi tareekh; Permit No khaali ho to series
#   - jitna bhara hai us ke hisaab se step: close-out bhara -> Closed, receiver bhara -> Work In Progress,
#     warna Draft
#   - HSE Register: area se department; status permits ke hisaab se
import frappe
from frappe.model.naming import make_autoname
from frappe.utils import formatdate, getdate


def execute():
    frappe.reload_doc("work_order_management", "doctype", "work_permit")
    frappe.reload_doc("work_order_management", "doctype", "hse_register")
    frappe.reload_doc("work_order_management", "doctype", "work_order_alert")

    for p in frappe.get_all(
        "Work Permit",
        fields=["name", "creation", "permit_no", "permit_date", "workflow_state", "work_status", "issuer_date",
                "sign_issuer_closeout", "permit_issued_to", "sign_permit_receiver"],
    ):
        values = {}
        date = p.permit_date or getdate(p.creation)
        if not p.permit_date:
            values["permit_date"] = date
        if not frappe.db.get_value("Work Permit", p.name, "reference_no"):
            values["reference_no"] = formatdate(date, "dd-MM-yyyy")
        if not p.permit_no:
            values["permit_no"] = make_autoname("WP-.YYYY.-.####")
        if not p.workflow_state:
            if p.work_status and (p.issuer_date or p.sign_issuer_closeout):
                values["workflow_state"] = "Closed"
            elif p.permit_issued_to or p.sign_permit_receiver:
                values["workflow_state"] = "Work In Progress"
            else:
                values["workflow_state"] = "Draft"
        frappe.db.set_value("Work Permit", p.name, values, update_modified=False)

    from work_order_management.work_order_management.doctype.hse_register.hse_register import guess_department
    from work_order_management.work_order_management.doctype.work_permit.work_permit import update_register_status

    for r in frappe.get_all("HSE Register", fields=["name", "area", "department"]):
        if not r.department:
            dept = guess_department(r.area)
            if dept:
                frappe.db.set_value("HSE Register", r.name, "department", dept, update_modified=False)
        if frappe.db.exists("Work Permit", {"hse_register": r.name}):
            update_register_status(r.name)
