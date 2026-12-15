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

// ---------- Repair history of the chosen vehicle
function vrr_history(frm) {
	const wrap = frm.fields_dict.history_html && frm.fields_dict.history_html.$wrapper;
	if (!wrap) return;
	const no = (frm.doc.vehicle_no || "").trim().toUpperCase();
	if (!no) {
		wrap.empty();
		vrr_last_card(frm, null, __("Choose the vehicle to see its last problem and repair."));
		return;
	}
	frappe.xcall(VRR_API + "get_vehicle_history", { vehicle_no: no, exclude: frm.doc.name }).then((rows) => {
		rows = rows || [];
		const esc = frappe.utils.escape_html;
		const money = (v) => (v ? format_currency(v) : "");
		if (frm.doc.docstatus === 0) vrr_fill_last(frm, rows[0]);
		vrr_last_card(frm, rows[0], __("No earlier repair request for {0}. This is its first.", [esc(no)]));
		if (!rows.length) {
			wrap.html(`<div class="text-muted" style="padding:6px 0">${__("No earlier repair request for {0}.", [esc(no)])}</div>`);
			return;
		}
		wrap.html(`
			<style>
				.vrr-h { width:100%; border-collapse:collapse; font-size:12.5px; }
				.vrr-h th { text-align:left; font-weight:600; color:var(--text-muted); font-size:11.5px; padding:6px 8px; border-bottom:1px solid var(--border-color); }
				.vrr-h td { padding:6px 8px; border-bottom:1px solid var(--border-color); vertical-align:top; }
				.vrr-h tr.req td { background:var(--subtle-fg); font-weight:600; }
				.vrr-h .area { display:inline-block; padding:0 7px; border-radius:999px; background:var(--bg-gray, #f3f3f3); font-size:11px; margin-right:6px; }
				.vrr-h .num { text-align:right; white-space:nowrap; }
				.vrr-h .done { color:var(--green-600, #16a34a); }
				.vrr-h .pend { color:var(--text-muted); font-style:italic; }
			</style>
			<table class="vrr-h">
				<thead><tr><th style="width:44%">${__("Problem")}</th><th>${__("Repair Done")}</th><th class="num">${__("Cost")}</th></tr></thead>
				<tbody>${rows.map((r) => `
					<tr class="req"><td colspan="3">
						<a href="/app/vehicle-repair-request/${encodeURIComponent(r.name)}">${esc(r.name)}</a>
						· ${frappe.datetime.str_to_user(r.date)}
						${r.current_meter_reading ? " · " + __("Mtr {0}", [format_number(r.current_meter_reading, null, 0)]) : ""}
						${r.employee_name ? " · " + esc(r.employee_name) : ""}
						${r.workshop ? " · " + esc(r.workshop) : ""}
						${r.total_cost ? `<span style="float:right">${money(r.total_cost)}</span>` : ""}
					</td></tr>
					${(r.problems || []).map((p) => `
					<tr>
						<td>${p.problem_type ? `<span class="area">${esc(__(p.problem_type))}</span>` : ""}${esc(p.problem || "")}</td>
						<td>${p.action_taken ? `<span class="done">${esc(p.action_taken)}</span>` : `<span class="pend">${__("Not recorded")}</span>`}</td>
						<td class="num">${money(p.cost)}</td>
					</tr>`).join("")}`).join("")}
				</tbody>
			</table>`);
	});
}

// Card at the top: what was wrong last time and what was repaired
function vrr_last_card(frm, r, empty_text) {
	const f = frm.fields_dict.last_repair_html;
	if (!f) return;
	const esc = frappe.utils.escape_html;
	if (!r) {
		f.$wrapper.html(`<div class="text-muted" style="padding:10px 14px;border:1px dashed var(--border-color);border-radius:8px">${empty_text}</div>`);
		return;
	}
	const probs = (r.problems || []).filter((p) => (p.problem || "").trim());
	const done = (r.problems || []).filter((p) => (p.action_taken || "").trim());
	const li = (p, k) => `<li>${p.problem_type ? `<b>${esc(__(p.problem_type))}:</b> ` : ""}${esc(p[k])}</li>`;
	const meta = [
		frappe.datetime.str_to_user(r.date),
		r.current_meter_reading ? __("Mtr {0}", [format_number(r.current_meter_reading, null, 0)]) : "",
		r.employee_name ? esc(r.employee_name) : "",
	].filter(Boolean).join(" · ");
	const repair_meta = [r.workshop ? esc(r.workshop) : "", r.repair_date ? frappe.datetime.str_to_user(r.repair_date) : "",
		r.total_cost ? format_currency(r.total_cost) : ""].filter(Boolean).join(" · ");
	f.$wrapper.html(`
		<style>
			.vrr-last { border:1px solid var(--border-color); border-left:4px solid var(--orange-500, #f97316); border-radius:8px; padding:12px 16px; }
			.vrr-last .top { display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; margin-bottom:8px; }
			.vrr-last .top a { font-weight:600; }
			.vrr-last .cols { display:grid; grid-template-columns:1fr 1fr; gap:16px; }
			.vrr-last h6 { margin:0 0 4px; font-size:11.5px; color:var(--text-muted); font-weight:600; text-transform:uppercase; letter-spacing:.04em; }
			.vrr-last ul { margin:0; padding-left:18px; }
			.vrr-last .muted { color:var(--text-muted); font-size:12px; margin-top:4px; }
			@media (max-width: 768px) { .vrr-last .cols { grid-template-columns:1fr; } }
		</style>
		<div class="vrr-last">
			<div class="top">
				<span>${__("Last request")}: <a href="/app/vehicle-repair-request/${encodeURIComponent(r.name)}">${esc(r.name)}</a></span>
				<span class="text-muted">${meta}</span>
			</div>
			<div class="cols">
				<div><h6>${__("Last Problem")}</h6>${probs.length ? `<ul>${probs.map((p) => li(p, "problem")).join("")}</ul>` : `<span class="text-muted">—</span>`}</div>
				<div><h6>${__("Last Repair Done")}</h6>${done.length ? `<ul>${done.map((p) => li(p, "action_taken")).join("")}</ul>` : `<span class="text-muted">${__("Not recorded yet")}</span>`}
					${repair_meta ? `<div class="muted">${repair_meta}</div>` : ""}</div>
			</div>
		</div>`);
}

// Show the last repair straight away (the server saves the same values on Save)
function vrr_fill_last(frm, r) {
	const lines = (fn) => ((r && r.problems) || []).filter((p) => (p[fn] || "").trim())
		.map((p) => (p.problem_type ? p.problem_type + ": " : "") + p[fn].trim()).join("\n");
	// set only what changed, so opening a saved form doesn't mark it "Not Saved"
	const put = (f, v) => { if ((frm.doc[f] || "") !== (v || "")) frm.set_value(f, v || ""); };
	put("last_request", r ? r.name : "");
	put("last_request_date", r ? r.date : "");
	put("last_problems", r ? lines("problem") : "");
	let rep = r ? lines("action_taken") : "";
	if (r && (r.workshop || r.repair_date)) {
		rep += (rep ? "\n" : "") + "(" + [r.workshop, r.repair_date ? frappe.datetime.str_to_user(r.repair_date) : ""].filter(Boolean).join(" · ") + ")";
	}
	put("last_repair", rep);
}

frappe.ui.form.on("Vehicle Repair Request", {
	onload_post_render(frm) {
		vrr_load_vehicles(frm, true);
	},

	refresh(frm) {
		vrr_history(frm);
		if (frm.doc.docstatus === 1 && !frm.doc.repair_date) {
			frm.set_intro(__("After the repair, fill Repair Done and Cost for each problem, the Workshop and the Repair Date, then press Update."), "blue");
		}
		// Repair Done / Cost are for Transport after submit; while drafting only the problem is written
		const grid = frm.fields_dict.problems.grid;
		["action_taken", "cost"].forEach((f) => grid.update_docfield_property(f, "read_only", frm.doc.docstatus === 0 ? 1 : 0));
		if (frm.is_new() && !(frm.doc.problems || []).length) frm.add_child("problems");
		frm.refresh_field("problems");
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
		vrr_history(frm);
		if (!frm.doc.vehicle_no) return;
		frappe.xcall(VRR_API + "get_last_reading", { vehicle_no: frm.doc.vehicle_no.trim().toUpperCase(), exclude: frm.doc.name })
			.then((r) => frm.set_value("last_meter_reading", r || 0));
	},

	car(frm) { if (frm.doc.car) frm.set_value("motor_cycle", 0); },
	motor_cycle(frm) { if (frm.doc.motor_cycle) frm.set_value("car", 0); },
});

frappe.ui.form.on("Vehicle Repair Problem", {
	cost(frm) {
		frm.set_value("total_cost", (frm.doc.problems || []).reduce((a, r) => a + (flt(r.cost) || 0), 0));
	},
	problems_remove(frm) {
		frm.set_value("total_cost", (frm.doc.problems || []).reduce((a, r) => a + (flt(r.cost) || 0), 0));
	},
});
