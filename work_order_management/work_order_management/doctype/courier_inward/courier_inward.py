import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime


class CourierInward(Document):
    def validate(self):
        self.tracking_no = (self.tracking_no or "").strip().upper() or None
        if not self.employee and not self.department:
            frappe.throw(_("Choose the employee or the department this courier is for."))
        if self.tracking_no:
            dup = frappe.db.get_value("Courier Inward", {"tracking_no": self.tracking_no, "courier_service": self.courier_service,
                                                         "name": ["!=", self.name]}, "name")
            if dup:
                frappe.msgprint(_("Tracking No. {0} is already entered in {1}.").format(self.tracking_no, dup),
                                indicator="orange", alert=True)

    def after_insert(self):
        """Tell the employee that a courier has arrived for them."""
        user = frappe.db.get_value("Employee", self.employee, "user_id") if self.employee else None
        if not user:
            return
        frappe.get_doc({
            "doctype": "Notification Log",
            "for_user": user,
            "type": "Alert",
            "document_type": self.doctype,
            "document_name": self.name,
            "subject": _("A courier ({0}) has arrived for you from {1}. Collect it from reception.").format(
                self.courier_service, self.sender_company or self.sender_name),
        }).insert(ignore_permissions=True)


@frappe.whitelist()
def hand_over(name: str, employee: str, remarks: str | None = None) -> None:
    doc = frappe.get_doc("Courier Inward", name)
    doc.check_permission("write")
    if doc.status != "Received":
        frappe.throw(_("This courier is already {0}.").format(doc.status))
    doc.status = "Handed Over"
    doc.handed_over_to = employee
    doc.handed_over_on = now_datetime()
    doc.handed_over_by = frappe.session.user
    if remarks:
        doc.remarks = ((doc.remarks or "") + "\n" + remarks).strip()
    doc.save()


@frappe.whitelist()
def return_to_sender(name: str, remarks: str) -> None:
    doc = frappe.get_doc("Courier Inward", name)
    doc.check_permission("write")
    doc.status = "Returned to Sender"
    doc.handed_over_on = now_datetime()
    doc.handed_over_by = frappe.session.user
    doc.remarks = ((doc.remarks or "") + "\n" + _("Returned: ") + remarks).strip()
    doc.save()
