// Vehicle Repair Request
// ATS Vehicle  : only the cars / bikes in the employee's Company Benefits can be chosen
// Personal     : number, make, model and CC are typed by hand
const VRR_API = "work_order_management.work_order_management.doctype.vehicle_repair_request.vehicle_repair_request.";

function vrr_set_choices(frm, list) {
	frm.set_df_property("vehicle_no", "options", list);
	const ctl = frm.fields_dict.vehicle_no;
	if (ctl && ctl.set_data) ctl.set_data(list);
}

function vrr_load_vehicles(frm, keep_choice) {
	if (!frm.doc.employee) {
		frm._vrr = { vehicles: [], maintenance: false };
		vrr_set_choices(frm, []);
		return Promise.resolve();
	}
	return frappe.xcall(VRR_API + "get_employee_vehicles", { employee: frm.doc.employee }).then((r) => {
		frm._vrr = r;
		const vs = r.vehicles || [];
		if (keep_choice) {
			vrr_apply_mode(frm);
			return;
		}
		// New employee chosen: decide ATS or Personal from his benefits
		frm.set_value("ats_vehicle", vs.length ? 1 : 0);
		frm.set_value("personal_vehicle", vs.length ? 0 : 1);
		vrr_apply_mode(frm);
		frm.set_value("vehicle_no", vs.length === 1 ? vs[0].vehicle_no : "");
		if (!vs.length) {
			frappe.show_alert({
				message: r.maintenance
					? __("No company car or bike for this employee (maintenance only). Personal Vehicle is ticked: type the vehicle.")
					: __("No company car or bike for this employee. Personal Vehicle is ticked: type the vehicle."),
				indicator: "orange",
			}, 7);
		}
	});
}

function vrr_apply_mode(frm) {
	const vs = (frm._vrr && frm._vrr.vehicles) || [];
	if (frm.doc.ats_vehicle) {
		vrr_set_choices(frm, vs.map((v) => ({ value: v.vehicle_no, label: v.vehicle_no, description: v.text })));
	} else {
		vrr_set_choices(frm, []); // free typing
	}
}

function vrr_fill_from_choice(frm) {
	if (!frm.doc.ats_vehicle) return;
	const v = ((frm._vrr && frm._vrr.vehicles) || []).find((x) => x.vehicle_no === frm.doc.vehicle_no);
	frm.set_value("make", v ? v.make : "");
	frm.set_value("model", v ? v.model : "");
	frm.set_value("cc", v ? v.cc : 0);
	frm.set_value("car", v && v.vehicle_type === "Car" ? 1 : 0);
	frm.set_value("motor_cycle", v && v.vehicle_type === "Motor Cycle" ? 1 : 0);
}

frappe.ui.form.on("Vehicle Repair Request", {
	onload_post_render(frm) {
		vrr_load_vehicles(frm, true);
	},

	employee(frm) {
		vrr_load_vehicles(frm, false);
	},

	ats_vehicle(frm) {
		if (frm.doc.ats_vehicle) {
			const vs = (frm._vrr && frm._vrr.vehicles) || [];
			if (frm.doc.employee && !vs.length) {
				frappe.msgprint(__("This employee has no company car or bike in Company Benefits. Use Personal Vehicle."));
				frm.set_value("ats_vehicle", 0);
				frm.set_value("personal_vehicle", 1);
				return;
			}
			frm.set_value("personal_vehicle", 0);
			vrr_apply_mode(frm);
			frm.set_value("vehicle_no", vs.length === 1 ? vs[0].vehicle_no : "");
		} else if (!frm.doc.personal_vehicle) {
			frm.set_value("personal_vehicle", 1);
		}
	},

	personal_vehicle(frm) {
		if (frm.doc.personal_vehicle) {
			frm.set_value("ats_vehicle", 0);
			vrr_apply_mode(frm);
			["vehicle_no", "make", "model"].forEach((f) => frm.set_value(f, ""));
			frm.set_value("cc", 0);
			frm.set_value("car", 0);
			frm.set_value("motor_cycle", 0);
		} else if (!frm.doc.ats_vehicle) {
			frm.set_value("ats_vehicle", 1);
		}
	},

	vehicle_no(frm) {
		vrr_fill_from_choice(frm);
		if (!frm.doc.vehicle_no) return;
		frappe.xcall(VRR_API + "get_last_reading", { vehicle_no: frm.doc.vehicle_no.trim().toUpperCase(), exclude: frm.doc.name })
			.then((r) => frm.set_value("last_meter_reading", r || 0));
	},

	car(frm) { if (frm.doc.car) frm.set_value("motor_cycle", 0); },
	motor_cycle(frm) { if (frm.doc.motor_cycle) frm.set_value("car", 0); },
});
