import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class VehicleRepairRequest(Document):
    def validate(self):
        vehicle = frappe.db.get_value(
            "Transport Vehicle", self.vehicle_no, ["ownership", "vehicle_type"], as_dict=True
        ) or frappe._dict()
        # Ticks come from the vehicle list when nothing is ticked
        if not (self.ats_vehicle or self.personal_vehicle):
            self.ats_vehicle = 1 if vehicle.ownership == "ATS Vehicle" else 0
            self.personal_vehicle = 1 if vehicle.ownership == "Personal Vehicle" else 0
        if not (self.car or self.motor_cycle):
            self.car = 1 if vehicle.vehicle_type == "Car" else 0
            self.motor_cycle = 1 if vehicle.vehicle_type == "Motor Cycle" else 0

        if self.ats_vehicle + self.personal_vehicle != 1:
            frappe.throw(_("Tick one: ATS Vehicle or Personal Vehicle."))
        if self.car + self.motor_cycle != 1:
            frappe.throw(_("Tick one: Car or Motor Cycle."))

        if flt(self.current_meter_reading) <= 0:
            frappe.throw(_("Enter the Current Meter Reading."))
        if flt(self.last_meter_reading) and flt(self.current_meter_reading) < flt(self.last_meter_reading):
            frappe.throw(
                _("Current Meter Reading ({0}) cannot be less than the Last Meter Reading ({1}).").format(
                    int(flt(self.current_meter_reading)), int(flt(self.last_meter_reading))
                )
            )

    def on_submit(self):
        self.update_vehicle_reading()

    def on_cancel(self):
        self.update_vehicle_reading()

    def update_vehicle_reading(self):
        """Vehicle's last reading = highest reading of its submitted requests."""
        latest = frappe.db.sql(
            "select max(current_meter_reading) from `tabVehicle Repair Request` where vehicle_no = %s and docstatus = 1",
            self.vehicle_no,
        )[0][0]
        frappe.db.set_value("Transport Vehicle", self.vehicle_no, "last_meter_reading", flt(latest))
