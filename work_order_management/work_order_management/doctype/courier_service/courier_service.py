from frappe.model.document import Document


class CourierService(Document):
    def validate(self):
        self.courier_name = (self.courier_name or "").strip()
