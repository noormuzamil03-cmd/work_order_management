import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, nowdate


class CourierOutward(Document):
    def validate(self):
        self.tracking_no = (self.tracking_no or "").strip().upper() or None
        if self.status == "Delivered" and not self.delivered_on:
            self.delivered_on = nowdate()
        if self.delivered_on and getdate(self.delivered_on) < getdate(self.dispatched_on):
            frappe.throw(_("Delivered On cannot be before the dispatch date."))
        if self.status in ("In Transit", "Delivered") and not self.tracking_no:
            frappe.msgprint(_("Enter the Tracking / CN No. so the courier can be traced."), indicator="orange", alert=True)
