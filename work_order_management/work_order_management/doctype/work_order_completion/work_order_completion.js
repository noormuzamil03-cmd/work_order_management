const WOC_HELP = {
	"Draft": ["Fill in the repair details, then use Actions → Send to Requester.", "blue"],
	"Pending Confirmation": ["Work done. Waiting for the requesting department to check it: Actions → Confirm Work Done (goes to the approver) or Not Satisfied (back for rework).", "blue"],
	"Rework Required": ["Sent back for rework. Read the Approver Remarks, correct the report, then Send to Requester again.", "red"],
	"Pending Approval": ["Waiting for approval. Approver: set Complaint Type and Work Status, save, then Approve or Send Back for Rework.", "orange"],
	"Approved": ["This report is approved and locked.", "green"],
};

frappe.ui.form.on("Work Order Completion", {
	setup(frm) {
		frm.set_query("work_order_slip", () => ({
			filters: { docstatus: 1, work_order_completion: ["is", "not set"] },
		}));
		const users = () => ({ filters: { enabled: 1, user_type: "System User" } });
		frm.set_query("completed_by", users);
		frm.set_query("received_by", users);
		frm.set_query("completed_by_employees", () => ({ query: "work_order_management.permissions.employee_search" }));
		frm.set_query("received_by_employee", () => ({ query: "work_order_management.permissions.employee_search" }));
	},

	onload(frm) {
		if (frm.is_new() && !frm.doc.completion_date) {
			frm.set_value("completion_date", frappe.datetime.get_today());
			frm.set_value("completion_time", frappe.datetime.now_time());
		}
	},

	refresh(frm) {
		if (frm.doc.work_order_slip) {
			frm.add_custom_button(__("Back to Slip"), () => {
				frappe.set_route("Form", "Work Order Slip", frm.doc.work_order_slip);
			});
		}

		const help = WOC_HELP[frm.doc.workflow_state || "Draft"];
		let intro = help ? __(help[0]) : "";
		if (frm.doc.workflow_state === "Rework Required" && woc_last_return(frm) === "returned") {
			intro = __("Returned by the requesting department (not satisfied). Read the Requester Remarks, finish the work, then Send to Requester again.");
		}
		frm.set_intro(intro, help ? help[1] : "");

		woc_render_time_summary(frm);
	},

	// Requesting department: confirm, or return with a reason
	before_workflow_action(frm) {
		const action = frm.selected_workflow_action;
		if (![__("Confirm Work Done"), "Confirm Work Done", __("Not Satisfied"), "Not Satisfied"].includes(action)) return;
		const returning = action === "Not Satisfied" || action === __("Not Satisfied");
		frappe.dom.unfreeze(); // the workflow freezes the screen before this step; the dialog needs it free
		return new Promise((resolve, reject) => {
			const d = new frappe.ui.Dialog({
				title: returning ? __("Not satisfied with the work") : __("Confirm work done"),
				fields: [
					{
						fieldtype: "HTML",
						options: `<p class="text-muted" style="margin-bottom:8px">${returning
							? __("The work order goes back to {0} for rework. Tell them what is still wrong.", [frappe.utils.escape_html((frm.doc.assigned_department || "").replace(/ - [^-]+$/, ""))])
							: __("You confirm the work on {0} is done properly. It then goes to the approver.", [frappe.utils.escape_html(frm.doc.machine_name || frm.doc.work_order_slip)])}</p>`,
					},
					{
						fieldname: "remarks",
						fieldtype: "Small Text",
						label: returning ? __("What is still wrong?") : __("Remarks (optional)"),
						reqd: returning ? 1 : 0,
						default: frm.doc.requester_remarks || "",
					},
				],
				primary_action_label: returning ? __("Return for Rework") : __("Confirm Work Done"),
				primary_action(v) {
					d.get_primary_btn().prop("disabled", true);
					frappe.xcall("work_order_management.requester_confirmation.set_requester_remarks", {
						name: frm.doc.name, remarks: v.remarks || "",
					}).then(() => { d.__done = true; d.hide(); frappe.dom.freeze(); resolve(); })
						.catch(() => d.get_primary_btn().prop("disabled", false));
				},
			});
			d.onhide = () => { if (!d.__done) reject(); };
			d.show();
		});
	},

	work_status(frm) {
		if (frm.doc.work_status === "Completed") {
			if (!frm.doc.completion_date) frm.set_value("completion_date", frappe.datetime.get_today());
			if (!frm.doc.completion_time) frm.set_value("completion_time", frappe.datetime.now_time());
		}
		frm.trigger("calc_downtime");
	},

	completion_date(frm) { frm.trigger("calc_downtime"); },
	completion_time(frm) { frm.trigger("calc_downtime"); },

	calc_downtime(frm) {
		// Downtime / Repair Time ab server khud nikalta hai (Send for Approval par).
	},
});

/* ---------- Time Summary: repair time vs confirmation wait vs approval wait ---------- */
// Repair time       = slip raised -> work done (department's time)
// Confirmation wait = work done -> requesting department confirmed / returned (all rounds)
// Approval wait     = confirmed -> approved / sent back (approver's time, all rounds)
// Total             = slip raised -> approved

// "returned" (requesting department) or "rework" (approver): who sent it back last
function woc_last_return(frm) {
	let log = [];
	try { log = JSON.parse(frm.doc.stage_log || "[]"); } catch (e) { log = []; }
	const last = log.slice().reverse().find((e) => e.event === "returned" || e.event === "rework");
	return last ? last.event : null;
}

function woc_dur(hours) {
	const mins = Math.max(0, Math.round(flt(hours) * 60));
	const d = Math.floor(mins / 1440);
	const h = Math.floor((mins % 1440) / 60);
	const m = mins % 60;
	if (d) return `${d}d ${h}h ${m}m`;
	if (h) return `${h}h ${m}m`;
	return `${m} min`;
}

function woc_dt(v) {
	return v ? frappe.datetime.str_to_user(v).replace(/:\d\d$/, "") : "";
}

function woc_user(u) {
	if (!u) return "";
	const info = frappe.user_info(u);
	return (info && info.fullname) || u;
}

function woc_render_time_summary(frm) {
	const field = frm.fields_dict.time_summary_html;
	if (!field) return;
	clearInterval(frm._woc_timer);

	const d = frm.doc;
	const esc = frappe.utils.escape_html;
	const state = d.workflow_state || "Draft";
	const dept = esc((d.assigned_department || "").replace(/ - [^-]+$/, ""));
	const slip_at = d.slip_date ? `${d.slip_date} ${d.slip_time || "00:00:00"}` : null;

	let log = [];
	try { log = JSON.parse(d.stage_log || "[]"); } catch (e) { log = []; }
	// Records from before the timeline existed
	if (!log.length && d.completion_date && ["Pending Approval", "Approved"].includes(state)) {
		log.push({ event: "sent", at: `${d.completion_date} ${d.completion_time || "00:00:00"}`, repair: d.downtime_hours });
		if (state === "Approved" && d.approved_on) {
			log.push({ event: "approved", at: d.approved_on, by: d.approved_by, waited: d.approval_wait_hours });
		}
	}

	const now = moment();
	const confirming = state === "Pending Confirmation";
	const c_since = d.confirmation_since;
	const c_running = confirming && c_since ? Math.max(now.diff(moment(c_since), "minutes") / 60, 0) : 0;
	const total_confirm = flt(d.confirmation_wait_hours) + c_running;
	const pending = state === "Pending Approval";
	const since = d.pending_since || (pending && d.completion_date ? `${d.completion_date} ${d.completion_time || "00:00:00"}` : null);
	const running = pending && since ? Math.max(now.diff(moment(since), "minutes") / 60, 0) : 0;
	const work_done = ["Pending Confirmation", "Pending Approval", "Approved"].includes(state);

	// Numbers
	const total_wait = flt(d.approval_wait_hours) + running;
	let repair = flt(d.downtime_hours);
	if (!work_done && slip_at) {
		repair = Math.max(now.diff(moment(slip_at), "minutes") / 60 - flt(d.approval_wait_hours) - flt(d.confirmation_wait_hours), 0);
	}
	let total = state === "Approved" ? flt(d.total_hours) || repair + total_confirm + total_wait
		: slip_at ? Math.max(now.diff(moment(slip_at), "minutes") / 60, 0) : 0;
	const pct = (x) => (total > 0 ? Math.max(Math.round((x / total) * 100), x > 0 ? 3 : 0) : 0);

	const repair_note = work_done ? __("Work done") : __("Repair still in progress");
	const wait_note = pending ? __("Waiting right now") : (state === "Approved" ? __("Approved") : (total_wait ? __("Previous rounds") : __("Not sent yet")));
	const confirm_note = confirming ? __("Waiting right now") : (d.confirmed_on ? __("Confirmed") : (total_confirm ? __("Previous rounds") : __("Not sent yet")));
	const req_dept = esc((d.requesting_department || "").replace(/ - [^-]+$/, ""));

	const card = (cls, title, who, value, note) => `
		<div class="woc-card ${cls}">
			<div class="woc-card-t">${title}</div>
			<div class="woc-card-v">${value}</div>
			<div class="woc-card-n">${who}${note ? " · " + note : ""}</div>
		</div>`;

	// Timeline rows
	const rows = [];
	rows.push(`<li class="raised"><b>${__("Slip raised")}</b><span>${woc_dt(slip_at)}</span></li>`);
	let round = 0;
	let last_rework = null;
	log.forEach((e) => {
		if (e.event === "sent") {
			round++;
			let took = "";
			if (round === 1 && e.repair != null) {
				took = `<em class="blue">${__("Repair time")}: ${woc_dur(e.repair)}</em>`;
			} else if (last_rework) {
				took = `<em class="blue">${__("Rework time")}: ${woc_dur(moment(e.at).diff(moment(last_rework), "minutes") / 60)}</em>`;
			}
			const sent_label = e.to === "requester" ? __("Work done · sent to requesting department") : __("Work done · sent for approval");
			rows.push(`<li class="sent"><b>${sent_label}${round > 1 ? " (" + __("round {0}", [round]) + ")" : ""}</b>
				<span>${woc_dt(e.at)}${e.by ? " · " + esc(woc_user(e.by)) : ""}</span>${took}</li>`);
		} else if (e.event === "confirmed") {
			rows.push(`<li class="confirmed"><b>${__("Confirmed by requesting department · sent for approval")}</b>
				<span>${woc_dt(e.at)}${e.by ? " · " + esc(woc_user(e.by)) : ""}</span>
				<em class="purple">${__("Requester took")}: ${woc_dur(e.waited)}</em>
				${e.remarks ? `<q>${esc(e.remarks)}</q>` : ""}</li>`);
		} else if (e.event === "returned") {
			last_rework = e.at;
			rows.push(`<li class="rework"><b>${__("Returned by requesting department · not satisfied")}</b>
				<span>${woc_dt(e.at)}${e.by ? " · " + esc(woc_user(e.by)) : ""}</span>
				<em class="purple">${__("Requester took")}: ${woc_dur(e.waited)}</em>
				${e.remarks ? `<q>${esc(e.remarks)}</q>` : ""}</li>`);
		} else if (e.event === "rework") {
			last_rework = e.at;
			rows.push(`<li class="rework"><b>${__("Sent back for rework")}</b>
				<span>${woc_dt(e.at)}${e.by ? " · " + esc(woc_user(e.by)) : ""}</span>
				<em class="orange">${__("Approver took")}: ${woc_dur(e.waited)}</em>
				${e.remarks ? `<q>${esc(e.remarks)}</q>` : ""}</li>`);
		} else if (e.event === "approved") {
			rows.push(`<li class="approved"><b>${__("Approved")}</b>
				<span>${woc_dt(e.at)}${e.by ? " · " + esc(woc_user(e.by)) : ""}</span>
				<em class="orange">${__("Approver took")}: ${woc_dur(e.waited)}</em></li>`);
		}
	});
	if (confirming) {
		rows.push(`<li class="waiting confirm"><b>${__("Waiting for {0} to confirm", [req_dept || __("requesting department")])}</b>
			<span>${__("since {0}", [woc_dt(c_since)])}</span>
			<em class="purple">${woc_dur(c_running)} ${__("so far")}</em></li>`);
	} else if (pending) {
		rows.push(`<li class="waiting"><b>${__("Waiting for approval")}</b>
			<span>${__("since {0}", [woc_dt(since)])}</span>
			<em class="orange">${woc_dur(running)} ${__("so far")}</em></li>`);
	} else if (!work_done) {
		rows.push(`<li class="todo"><b>${state === "Rework Required" ? __("Rework in progress") : __("Repair in progress")}</b>
			<span>${__("Use Actions → Send to Requester when the work is done")}</span></li>`);
	}

	field.$wrapper.html(`
		<style>
			.woc-ts { margin: 2px 0 6px; }
			.woc-cards { display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap:12px; }
			@media (max-width: 1100px) { .woc-cards { grid-template-columns: repeat(2, minmax(0,1fr)); } }
			@media (max-width: 768px) { .woc-cards { grid-template-columns: 1fr; } }
			.woc-card { border:1px solid var(--border-color); border-top:4px solid var(--gray-400, #9ca3af); border-radius:10px; padding:10px 14px; background:var(--card-bg); }
			.woc-card.repair { border-top-color: var(--blue-500); }
			.woc-card.wait { border-top-color: var(--orange-500); }
			.woc-card.confirm { border-top-color: var(--purple-500, #8b5cf6); }
			.woc-card.total { border-top-color: var(--green-500); }
			.woc-card-t { font-size:12px; font-weight:600; color:var(--text-muted); text-transform:uppercase; letter-spacing:.04em; }
			.woc-card-v { font-size:22px; font-weight:700; color:var(--text-color); margin:2px 0; font-variant-numeric: tabular-nums; }
			.woc-card-n { font-size:12px; color:var(--text-muted); }
			.woc-bar { display:flex; height:10px; border-radius:999px; overflow:hidden; background:color-mix(in srgb, var(--text-muted) 18%, transparent); margin:12px 0 4px; }
			.woc-bar .r { background: var(--blue-500); }
			.woc-bar .w { background: var(--orange-500); }
			.woc-bar .c { background: var(--purple-500, #8b5cf6); }
			.woc-legend { display:flex; gap:16px; font-size:12px; color:var(--text-muted); }
			.woc-legend i { display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:5px; vertical-align:-1px; }
			.woc-tl { list-style:none; margin:14px 0 0; padding:0 0 0 18px; border-left:2px solid var(--border-color); }
			.woc-tl li { position:relative; padding:0 0 12px 10px; display:flex; flex-wrap:wrap; gap:4px 10px; align-items:baseline; }
			.woc-tl li::before { content:""; position:absolute; left:-25px; top:4px; width:12px; height:12px; border-radius:50%; background:var(--card-bg); border:2px solid var(--gray-400); }
			.woc-tl li.sent::before { border-color: var(--blue-500); background: var(--blue-500); }
			.woc-tl li.rework::before { border-color: var(--red-500); background: var(--red-500); }
			.woc-tl li.approved::before { border-color: var(--green-500); background: var(--green-500); }
			.woc-tl li.confirmed::before { border-color: var(--purple-500, #8b5cf6); background: var(--purple-500, #8b5cf6); }
			.woc-tl li.waiting.confirm::before { border-color: var(--purple-500, #8b5cf6); }
			.woc-tl li.waiting::before { border-color: var(--orange-500); animation: woc-blink 1.4s ease-in-out infinite; }
			.woc-tl li.raised::before { border-color: var(--gray-600); background: var(--gray-600); }
			@keyframes woc-blink { 50% { opacity:.3; } }
			@media (prefers-reduced-motion: reduce) { .woc-tl li.waiting::before { animation:none; } }
			.woc-tl b { font-weight:600; color:var(--text-color); }
			.woc-tl span { font-size:12.5px; color:var(--text-muted); }
			.woc-tl em { font-style:normal; font-size:12px; font-weight:600; padding:1px 8px; border-radius:999px; }
			.woc-tl em.blue { color:var(--blue-500); border:1px solid color-mix(in srgb, var(--blue-500) 45%, transparent); }
			.woc-tl em.orange { color:var(--orange-500); border:1px solid color-mix(in srgb, var(--orange-500) 45%, transparent); }
			.woc-tl em.purple { color:var(--purple-500, #8b5cf6); border:1px solid color-mix(in srgb, var(--purple-500, #8b5cf6) 45%, transparent); }
			.woc-tl q { flex-basis:100%; font-size:12.5px; color:var(--text-muted); quotes:"“" "”"; }
		</style>
		<div class="woc-ts">
			<div class="woc-cards">
				${card("repair", __("Repair time"), dept || __("Department"), woc_dur(repair), repair_note)}
				${card("confirm", __("Confirmation wait"), req_dept || __("Requesting department"), woc_dur(total_confirm), confirm_note)}
				${card("wait", __("Approval wait"), __("Approver"), woc_dur(total_wait), wait_note)}
				${card("total", __("Total time"), __("Slip to approval"), woc_dur(total), state === "Approved" ? __("Closed") : __("Still open"))}
			</div>
			<div class="woc-bar"><div class="r" style="width:${pct(repair)}%"></div><div class="c" style="width:${pct(total_confirm)}%"></div><div class="w" style="width:${pct(total_wait)}%"></div></div>
			<div class="woc-legend">
				<span><i style="background:var(--blue-500)"></i>${__("Repair (department)")}</span>
				<span><i style="background:var(--purple-500, #8b5cf6)"></i>${__("Waiting for confirmation (requesting department)")}</span>
				<span><i style="background:var(--orange-500)"></i>${__("Waiting for approval (approver)")}</span>
			</div>
			<ul class="woc-tl">${rows.join("")}</ul>
		</div>`);

	// keep the running clock fresh while the form is open
	if (!d.__islocal && (pending || confirming || !work_done)) {
		frm._woc_timer = setInterval(() => {
			if (cur_frm === frm && frm.doc.name === d.name) woc_render_time_summary(frm);
			else clearInterval(frm._woc_timer);
		}, 60000);
	}
}

/* ---------- Urdu / English typing and right-to-left display ---------- */
(function () {
	const MAP = {
		a: "ا", b: "ب", c: "چ", d: "د", e: "ع", f: "ف", g: "گ", h: "ھ", i: "ی", j: "ج",
		k: "ک", l: "ل", m: "م", n: "ن", o: "ہ", p: "پ", q: "ق", r: "ر", s: "س", t: "ت",
		u: "ء", v: "ط", w: "و", x: "ش", y: "ے", z: "ز",
		A: "آ", B: "ب", C: "ث", D: "ڈ", E: "ع", F: "ف", G: "غ", H: "ح", I: "ی", J: "ض",
		K: "خ", L: "ل", M: "م", N: "ں", O: "ۃ", P: "پ", Q: "ق", R: "ڑ", S: "ص", T: "ٹ",
		U: "ئ", V: "ظ", W: "و", X: "ژ", Y: "ۓ", Z: "ذ",
		",": "،", "?": "؟", ";": "؛", ".": "۔",
	};
	const KEY = "wom_urdu_typing";
	const TYPE_FIELDS = ["details_of_defects", "remarks", "approver_remarks", "requester_remarks"];
	const VIEW_FIELDS = ["defect_description", "details_of_defects", "remarks", "approver_remarks", "requester_remarks"];
	const is_on = () => localStorage.getItem(KEY) !== "0";

	function add_style() {
		if (document.getElementById("wom-woc-urdu-style-v3")) return;
		const selectors = VIEW_FIELDS.map((f) =>
			`[data-fieldname="${f}"] textarea, [data-fieldname="${f}"] .control-value, [data-fieldname="${f}"] .like-disabled-input`
		).join(", ");
		const style = document.createElement("style");
		style.id = "wom-woc-urdu-style-v3";
		style.textContent = `
			${selectors} {
				unicode-bidi: plaintext;
				text-align: start;
				font-family: "Noto Nastaliq Urdu", "Jameel Noori Nastaleeq", "Urdu Typesetting", "Noto Naskh Arabic", sans-serif;
				font-size: 16px;
				line-height: 2;
			}
			.wom-lang-switch {
				display: inline-flex; margin-left: 8px; vertical-align: middle; user-select: none;
				border: 1px solid var(--border-color); border-radius: 10px; overflow: hidden;
			}
			.wom-lang-switch [data-lang] { font-size: 11px; padding: 1px 10px; cursor: pointer; }
			.wom-lang-switch [data-lang].active { background: var(--primary); color: #fff; }
		`;
		document.head.appendChild(style);
	}

	function update_switches() {
		const on = is_on();
		$(".wom-lang-switch").each(function () {
			$(this).find('[data-lang="ur"]').toggleClass("active", on);
			$(this).find('[data-lang="en"]').toggleClass("active", !on);
		});
	}

	function setup_field(frm, fieldname) {
		const field = frm.fields_dict[fieldname];
		if (!field) return;

		if (frm.doc.docstatus !== 0) {
			field.$wrapper.find(".wom-lang-switch").remove();
			return;
		}
		if (!field.$input) return;
		const $input = field.$input;

		if (!field.$wrapper.find(".wom-lang-switch").length) {
			const $switch = $(
				'<span class="wom-lang-switch">' +
					'<span data-lang="ur" title="' + __("Type in Urdu") + '">اردو</span>' +
					'<span data-lang="en" title="' + __("Type in English") + '">English</span>' +
				"</span>"
			).appendTo(field.$wrapper.find(".control-label").first());

			$switch.on("click", "[data-lang]", function (e) {
				e.preventDefault();
				e.stopPropagation();
				localStorage.setItem(KEY, $(this).attr("data-lang") === "ur" ? "1" : "0");
				update_switches();
				$input.trigger("focus");
			});
		}
		update_switches();

		if ($input.data("wom-urdu")) return;
		$input.data("wom-urdu", true);

		$input.on("keydown", (e) => {
			if (!is_on() || e.ctrlKey || e.metaKey || e.altKey) return;
			const ch = MAP[e.key];
			if (!ch) return;
			e.preventDefault();
			if (!document.execCommand("insertText", false, ch)) {
				const el = $input[0];
				const start = el.selectionStart;
				const end = el.selectionEnd;
				el.value = el.value.slice(0, start) + ch + el.value.slice(end);
				el.selectionStart = el.selectionEnd = start + ch.length;
				$input.trigger("input");
			}
		});
	}

	frappe.ui.form.on("Work Order Completion", {
		refresh(frm) {
			add_style();
			TYPE_FIELDS.forEach((f) => setup_field(frm, f));
		},
	});
})();