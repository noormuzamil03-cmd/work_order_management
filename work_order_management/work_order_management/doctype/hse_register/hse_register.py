# Copyright (c) 2026, ATS Synthetic
# HSE Register: HSE team bharti hai. Area ka production department chuna jata hai aur
# usi department ko Work Permit banane ka popup jata hai. Status khud chalta hai
# (koi permit khula ho to Pending, sab close ho jayein to OK + Close Date).
import frappe
from frappe.model.document import Document


def _key(text):
    return "".join(ch for ch in (text or "").lower() if ch.isalnum())


def guess_department(area):
    """'Wet-3' -> 'WET-3 - ATS' (naam milakar). Na mile to None."""
    if not area:
        return None
    want = _key(area)
    for d in frappe.get_all("Department", filters={"is_group": 0}, fields=["name", "department_name"]):
        if want in (_key(d.department_name), _key(d.name.rsplit(" - ", 1)[0])):
            return d.name
    return None


@frappe.whitelist()
def department_for_area(area: str) -> str | None:
    return guess_department(area)


class HSERegister(Document):
    def validate(self):
        # Card No = Employee ID
        self.card_no = self.employee or ""
        self.receiver_card_no = self.receiver or ""
        if not self.department:
            self.department = guess_department(self.area)
        if not self.department:
            frappe.throw("Production Department chunein (is Area ka department khud nahi mila).")
        if self.is_new():
            self.status = "Pending"
        if self.close_date and self.date and str(self.close_date) < str(self.date):
            frappe.throw("Close Date, Date se pehle nahi ho sakti.")

    def on_update(self):
        # register ka colour badla to us ke khule permits ka colour bhi
        if self.has_value_changed("color") and self.color:
            for name in frappe.get_all("Work Permit", filters={"hse_register": self.name,
                                                               "workflow_state": ["not in", ["Closed", "Cancelled"]]},
                                       pluck="name"):
                frappe.db.set_value("Work Permit", name, "permit_color", self.color, update_modified=False)

    def after_insert(self):
        from work_order_management.permit_alerts import on_register_created

        on_register_created(self)

    def on_trash(self):
        from work_order_management.permit_alerts import close_alerts

        close_alerts("HSE Register", self.name, "Register deleted", delete=True)
