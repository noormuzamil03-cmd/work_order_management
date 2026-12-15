import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

# Employee → Company Benefits → Other Benefit (child table "Benefit")
VEHICLE_BENEFITS = {"Car": "Car", "Bike": "Motor Cycle"}
MODEL_PREFIXES = ("CD", "GD", "CG", "YB", "METRO")


def _has_digit(t):
    return any(ch.isdigit() for ch in t)


def _has_letter(t):
    return any(ch.isalpha() for ch in t)


def parse_vehicle(text):
    """'HONDA CIVIC 1800CC LEA-17-6636' or 'AUZ-3679 Honda CD-70' -> number, make, model, cc.
    Only reads the text; nothing is saved."""
    tokens = " ".join((text or "").split()).split(" ") if text else []
    cc, plates, rest = 0, [], []
    for t in tokens:
        u = t.upper()
        if u.endswith("CC") and u[:-2].isdigit():
            cc = int(u[:-2])
        elif "-" in t and _has_digit(t) and _has_letter(t) and len(t) >= 5 and not u.startswith(MODEL_PREFIXES):
            plates.append(t)
        else:
            rest.append(t)
    number = plates[-1].upper().strip(",.") if plates else ""
    rest += plates[:-1]
    make = rest[0].title() if rest else ""
    model = " ".join(rest[1:])
    if make.lower() == "lancer":
        make, model = "Mitsubishi", "Lancer"
    elif make.lower() == "coure":
        make, model = "Daihatsu", "Cuore"
    elif make.lower().startswith("metro-"):
        make, model = "Metro", make.split("-", 1)[1]
    if not cc and model:
        digits = ""
        for ch in model:
            if ch.isdigit():
                digits += ch
            elif digits:
                break
        cc = int(digits) if digits and len(digits) <= 3 else 0
    return {"vehicle_no": number or (text or "").strip(), "make": make, "model": model, "cc": cc}


@frappe.whitelist()
def get_employee_vehicles(employee: str) -> dict:
    """Vehicles the company gave this employee (Car / Bike rows of Company Benefits)."""
    if not employee:
        return {"vehicles": [], "maintenance": False}
    if not frappe.has_permission("Vehicle Repair Request", "read"):
        frappe.throw(_("Not permitted"), frappe.PermissionError)
    rows = frappe.get_all(
        "Benefit",
        filters={"parent": employee, "parenttype": "Employee"},
        fields=["benefit", "type"],
        order_by="idx asc",
    )
    vehicles = []
    for r in rows:
        if r.benefit in VEHICLE_BENEFITS and (r.type or "").strip():
            v = parse_vehicle(r.type)
            v.update(vehicle_type=VEHICLE_BENEFITS[r.benefit], text=r.type.strip())
            if v["vehicle_no"] not in [x["vehicle_no"] for x in vehicles]:
                vehicles.append(v)
    return {"vehicles": vehicles, "maintenance": any(r.benefit == "Maintenance" for r in rows)}


@frappe.whitelist()
def get_last_reading(vehicle_no: str, exclude: str | None = None) -> float:
    filters = {"vehicle_no": vehicle_no, "docstatus": 1}
    if exclude:
        filters["name"] = ["!=", exclude]
    rows = frappe.get_all("Vehicle Repair Request", filters=filters, fields=["current_meter_reading"],
                          order_by="date desc, creation desc", limit=1)
    return flt(rows[0].current_meter_reading) if rows else 0


class VehicleRepairRequest(Document):
    def validate(self):
        self.vehicle_no = (self.vehicle_no or "").strip().upper()
        if not self.company:
            self.company = (frappe.db.get_value("Employee", self.employee, "company")
                            or frappe.defaults.get_user_default("Company")
                            or frappe.db.get_single_value("Global Defaults", "default_company"))

        if (self.ats_vehicle or 0) + (self.personal_vehicle or 0) != 1:
            frappe.throw(_("Tick one: ATS Vehicle or Personal Vehicle."))

        if self.ats_vehicle:
            given = {v["vehicle_no"]: v for v in get_employee_vehicles(self.employee)["vehicles"]}
            if not given:
                frappe.throw(_("{0} has no car or bike in Company Benefits. Tick Personal Vehicle and type the vehicle.")
                             .format(self.employee_name or self.employee))
            if self.vehicle_no not in given:
                frappe.throw(_("Vehicle {0} is not given to {1}. Choose one of: {2}").format(
                    frappe.bold(self.vehicle_no), self.employee_name or self.employee, ", ".join(given)))
            v = given[self.vehicle_no]
            self.make, self.model, self.cc = v["make"], v["model"], v["cc"]
            self.car = 1 if v["vehicle_type"] == "Car" else 0
            self.motor_cycle = 1 if v["vehicle_type"] == "Motor Cycle" else 0
        elif not self.make:
            frappe.throw(_("Enter the Make of the personal vehicle."))

        if (self.car or 0) + (self.motor_cycle or 0) != 1:
            frappe.throw(_("Tick one: Car or Motor Cycle."))

        if flt(self.current_meter_reading) <= 0:
            frappe.throw(_("Enter the Current Meter Reading."))
        if flt(self.last_meter_reading) and flt(self.current_meter_reading) < flt(self.last_meter_reading):
            frappe.throw(
                _("Current Meter Reading ({0}) cannot be less than the Last Meter Reading ({1}).").format(
                    int(flt(self.current_meter_reading)), int(flt(self.last_meter_reading))
                )
            )
