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


def _problem_text(rows):
    return "\n".join(
        f"{r.problem_type}: {(r.problem or '').strip()}" if r.problem_type else (r.problem or "").strip()
        for r in rows if (r.problem or "").strip()
    )


def _repair_text(rows, workshop=None, repair_date=None):
    lines = [
        f"{r.problem_type + ': ' if r.problem_type else ''}{(r.action_taken or '').strip()}"
        for r in rows if (r.action_taken or "").strip()
    ]
    tail = " · ".join(x for x in (workshop, frappe.utils.formatdate(repair_date) if repair_date else None) if x)
    if tail:
        lines.append(f"({tail})")
    return "\n".join(lines)


def _previous_requests(vehicle_no, exclude=None, limit=10, before=None):
    if not vehicle_no:
        return []
    filters = {"vehicle_no": vehicle_no, "docstatus": 1}
    if exclude and not str(exclude).startswith("new-"):
        filters["name"] = ["!=", exclude]
    if before:
        filters["creation"] = ["<", before]
    return frappe.get_all(
        "Vehicle Repair Request", filters=filters,
        fields=["name", "date", "employee_name", "current_meter_reading", "description_of_problem",
                "workshop", "repair_date", "total_cost"],
        order_by="date desc, creation desc", limit=limit,
    )


@frappe.whitelist()
def get_vehicle_history(vehicle_no: str, exclude: str | None = None) -> list:
    """Earlier submitted requests of this vehicle with their problems and repairs, newest first."""
    if not frappe.has_permission("Vehicle Repair Request", "read"):
        frappe.throw(_("Not permitted"), frappe.PermissionError)
    out = []
    for r in _previous_requests((vehicle_no or "").strip().upper(), exclude):
        rows = frappe.get_all("Vehicle Repair Problem", filters={"parent": r.name, "parenttype": "Vehicle Repair Request"},
                              fields=["problem_type", "problem", "action_taken", "cost"], order_by="idx asc")
        if not rows and r.description_of_problem:
            rows = [frappe._dict(problem_type="", problem=r.description_of_problem, action_taken="", cost=0)]
        r["problems"] = rows
        out.append(r)
    return out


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

        self.problems = [r for r in self.problems if (r.problem or "").strip() or (r.action_taken or "").strip()]
        for i, r in enumerate(self.problems, 1):
            r.idx = i
        if not self.problems and not (self.description_of_problem or "").strip():
            frappe.throw(_("Add at least one problem in the Problems table."))
        for r in self.problems:
            if not (r.problem or "").strip():
                frappe.throw(_("Row {0}: describe the problem.").format(r.idx))
        if self.docstatus == 0:
            # Repair details belong to Transport after submit
            self.workshop = self.repair_date = None
            for r in self.problems:
                r.action_taken, r.cost = None, 0
        self.set_total_cost()
        self.set_last_repair()

        if flt(self.current_meter_reading) <= 0:
            frappe.throw(_("Enter the Current Meter Reading."))
        if flt(self.last_meter_reading) and flt(self.current_meter_reading) < flt(self.last_meter_reading):
            frappe.throw(
                _("Current Meter Reading ({0}) cannot be less than the Last Meter Reading ({1}).").format(
                    int(flt(self.current_meter_reading)), int(flt(self.last_meter_reading))
                )
            )

    def before_update_after_submit(self):
        self.set_total_cost()

    def set_total_cost(self):
        self.total_cost = sum(flt(r.cost) for r in self.problems)

    def set_last_repair(self):
        """Snapshot of this vehicle's previous request, so the form and print show what was done last."""
        prev = _previous_requests(self.vehicle_no, self.name, limit=1, before=None if self.is_new() else self.creation)
        if not prev:
            self.last_request = self.last_request_date = self.last_problems = self.last_repair = None
            return
        p = prev[0]
        rows = frappe.get_all("Vehicle Repair Problem", filters={"parent": p.name, "parenttype": "Vehicle Repair Request"},
                              fields=["problem_type", "problem", "action_taken"], order_by="idx asc")
        self.last_request = p.name
        self.last_request_date = p.date
        self.last_problems = _problem_text(rows) or (p.description_of_problem or "").strip()
        self.last_repair = _repair_text(rows, p.workshop, p.repair_date) or None
