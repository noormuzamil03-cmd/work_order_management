from frappe.model.document import Document


class TransportVehicle(Document):
    def validate(self):
        self.vehicle_no = (self.vehicle_no or "").strip().upper()
