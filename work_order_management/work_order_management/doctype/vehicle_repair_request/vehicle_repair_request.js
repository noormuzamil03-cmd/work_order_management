// Vehicle Repair Request
const VRR_PAIRS = [["ats_vehicle", "personal_vehicle"], ["car", "motor_cycle"]];

frappe.ui.form.on("Vehicle Repair Request", {
	setup(frm) {
		frm.set_query("vehicle_no", () => ({ filters: { disabled: 0 } }));
	},

	vehicle_no(frm) {
		if (!frm.doc.vehicle_no) return;
		frappe.db
			.get_value("Transport Vehicle", frm.doc.vehicle_no, ["ownership", "vehicle_type", "last_meter_reading"])
			.then((r) => {
				const v = r.message || {};
				frm.set_value("ats_vehicle", v.ownership === "ATS Vehicle" ? 1 : 0);
				frm.set_value("personal_vehicle", v.ownership === "Personal Vehicle" ? 1 : 0);
				frm.set_value("car", v.vehicle_type === "Car" ? 1 : 0);
				frm.set_value("motor_cycle", v.vehicle_type === "Motor Cycle" ? 1 : 0);
				frm.set_value("last_meter_reading", v.last_meter_reading || 0);
			});
	},
});

// Each pair works like a choice: ticking one clears the other
VRR_PAIRS.forEach(([a, b]) => {
	frappe.ui.form.on("Vehicle Repair Request", a, (frm) => { if (frm.doc[a]) frm.set_value(b, 0); });
	frappe.ui.form.on("Vehicle Repair Request", b, (frm) => { if (frm.doc[b]) frm.set_value(a, 0); });
});
