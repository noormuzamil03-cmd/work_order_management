# Copyright (c) 2026, ATS Synthetic
import frappe
from frappe.model.document import Document


class HSERegister(Document):
    def validate(self):
        # Card No = Employee ID
        self.card_no = self.employee or ""
        self.receiver_card_no = self.receiver or ""
        if self.close_date and self.date and str(self.close_date) < str(self.date):
            frappe.throw("Close Date, Date se pehle nahi ho sakti.")