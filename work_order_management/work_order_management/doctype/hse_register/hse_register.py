# Copyright (c) 2026, ATS Synthetic
# HSE Register: raised by the HSE team. The area's production department is selected and
# that department is notified to raise a Work Permit. Status is maintained automatically
# (Pending while any permit is open; OK + Close Date once all are closed).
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


@frappe.whitelist()
def area_options() -> list:
    """Area list: every active department (not groups), plus the older area names."""
    if not frappe.has_permission("HSE Register", "read"):
        frappe.throw("Not permitted", frappe.PermissionError)
    out, seen = [], set()
    for d in frappe.get_all("Department", filters={"is_group": 0, "disabled": 0},
                            fields=["name", "department_name", "parent_department"], limit_page_length=0):
        label = d.department_name or d.name.rsplit(" - ", 1)[0]
        if _key(label) in seen:
            continue
        seen.add(_key(label))
        group = (d.parent_department or "").rsplit(" - ", 1)[0]
        out.append({"value": label, "label": label, "description": group})
    old = frappe.get_meta("HSE Register").get_field("area").options or ""
    for a in old.split("\n"):
        a = a.strip()
        if a and _key(a) not in seen:
            seen.add(_key(a))
            out.append({"value": a, "label": a, "description": "Area"})
    out.sort(key=lambda x: x["label"].lower())
    return out


class HSERegister(Document):
    def validate(self):
        # Card No = Employee ID
        self.card_no = self.employee or ""
        self.receiver_card_no = self.receiver or ""
        if not self.department:
            self.department = guess_department(self.area)
        if not self.department:
            frappe.throw("Please select the Production Department (it could not be determined from this Area).")
        if self.is_new():
            self.status = "Pending"
        if self.close_date and self.date and str(self.close_date) < str(self.date):
            frappe.throw("Close Date cannot be earlier than Date.")

    def on_update(self):
        # if the register colour changes, update its open permits too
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
