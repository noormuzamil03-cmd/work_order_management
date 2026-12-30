const WOS_COLORS = {
	"Not Started": "gray",
	"In Progress": "blue",
	"Pending Confirmation": "purple",
	"Pending Approval": "orange",
	"Rework Required": "red",
	"Completed": "green",
};

/* ---------- Urdu / English typing for Defect Description ---------- */

const URDU_MAP = {
	a: "ا", b: "ب", c: "چ", d: "د", e: "ع", f: "ف", g: "گ", h: "ھ", i: "ی", j: "ج",
	k: "ک", l: "ل", m: "م", n: "ن", o: "ہ", p: "پ", q: "ق", r: "ر", s: "س", t: "ت",
	u: "ء", v: "ط", w: "و", x: "ش", y: "ے", z: "ز",
	A: "آ", B: "ب", C: "ث", D: "ڈ", E: "ع", F: "ف", G: "غ", H: "ح", I: "ی", J: "ض",
	K: "خ", L: "ل", M: "م", N: "ں", O: "ۃ", P: "پ", Q: "ق", R: "ڑ", S: "ص", T: "ٹ",
	U: "ئ", V: "ظ", W: "و", X: "ژ", Y: "ۓ", Z: "ذ",
	",": "،", "?": "؟", ";": "؛", ".": "۔",
};
const URDU_KEY = "wom_urdu_typing";

function wom_urdu_on() {
	return localStorage.getItem(URDU_KEY) !== "0";
}

function wom_add_urdu_style() {
	if (document.getElementById("wom-urdu-style-v2")) return;
	const style = document.createElement("style");
	style.id = "wom-urdu-style-v2";
	style.textContent = `
		[data-fieldname="defect_description"] textarea,
		[data-fieldname="defect_description"] .control-value,
		[data-fieldname="defect_description"] .like-disabled-input {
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

function wom_update_switches() {
	const on = wom_urdu_on();
	$(".wom-lang-switch").each(function () {
		$(this).find('[data-lang="ur"]').toggleClass("active", on);
		$(this).find('[data-lang="en"]').toggleClass("active", !on);
	});
}

function wom_setup_urdu(frm) {
	wom_add_urdu_style();
	const field = frm.fields_dict.defect_description;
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
			localStorage.setItem(URDU_KEY, $(this).attr("data-lang") === "ur" ? "1" : "0");
			wom_update_switches();
			$input.trigger("focus");
		});
	}
	wom_update_switches();

	if ($input.data("wom-urdu")) return;
	$input.data("wom-urdu", true);

	$input.on("keydown", (e) => {
		if (!wom_urdu_on() || e.ctrlKey || e.metaKey || e.altKey) return;
		const ch = URDU_MAP[e.key];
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

/* ---------- Form ---------- */

const WOM_ALLOWED_SHIFTS = ["General Shift", "Shift-A", "Shift-B"];

frappe.ui.form.on("Work Order Slip", {
	setup(frm) {
		frm.set_query("requested_by", () => ({ filters: { enabled: 1, user_type: "System User" } }));
		// Only these shifts can be selected (also enforced on the server)
		frm.set_query("shift", () => ({ filters: { name: ["in", WOM_ALLOWED_SHIFTS] } }));
		// Work goes to a working department (Mechanical-1, -2 …), not a group or a disabled one
		frm.set_query("assigned_department", () => ({ filters: { is_group: 0, disabled: 0 } }));
	},

	onload(frm) {
		if (frm.is_new() && !frm.doc.time) {
			frm.set_value("time", frappe.datetime.now_time());
		}
		if (frm.is_new() && !frm.doc.requested_by_employee) {
			frm.set_value("requested_by", frappe.session.user);
			frappe.db.get_value("Employee", { user_id: frappe.session.user, status: "Active" }, "name").then((r) => {
				if (r.message && r.message.name) {
					frm.set_value("requested_by_employee", r.message.name);
				} else {
					frm.set_value("requested_by_name", frappe.session.user_fullname || frappe.session.user);
				}
			});
		}
	},

	refresh(frm) {
		wom_setup_urdu(frm);

		if (frm.doc.docstatus !== 1) return;

		if (frm.doc.work_order_completion) {
			frm.add_custom_button(__("View Work Report"), () => {
				frappe.set_route("Form", "Work Order Completion", frm.doc.work_order_completion);
			});
		} else {
			frm.add_custom_button(
				__("{0} - Work Report", [frm.doc.assigned_department]),
				() => frappe.new_doc("Work Order Completion", { work_order_slip: frm.doc.name }),
				__("Create")
			);
		}

		frm.dashboard.add_indicator(
			__("Work Status: {0}", [__(frm.doc.work_status === "Pending Approval" ? "Awaiting Approval"
				: frm.doc.work_status === "Pending Confirmation" ? "Awaiting Confirmation" : frm.doc.work_status)]),
			WOS_COLORS[frm.doc.work_status] || "blue"
		);

		wos_set_headline(frm);
	},
});

/* ---------- Headline: kis ke paas pending hai ---------- */

function wos_set_headline(frm) {
	if (frm.doc.docstatus !== 1 || !frm.doc.assigned_department) return;
	const esc = frappe.utils.escape_html;
	const dept = esc((frm.doc.assigned_department || "").replace(/ - [^-]+$/, ""));
	const status = frm.doc.work_status || "Not Started";

	if (status === "Completed") {
		frm.dashboard.set_headline_alert(`<span class="indicator green">${__("Completed and approved")}</span>`, "green");
		return;
	}

	if (status === "Pending Confirmation") {
		const req = esc((frm.doc.requesting_department || "").replace(/ - [^-]+$/, "")) || __("the requesting department");
		const show = (since) => {
			const age = since ? " · " + __("waiting since {0}", [frappe.datetime.prettyDate(since)]) : "";
			const link = frm.doc.work_order_completion
				? ` <a href="/app/work-order-completion/${encodeURIComponent(frm.doc.work_order_completion)}">${__("Open to confirm")}</a>`
				: "";
			frm.dashboard.set_headline_alert(
				`<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
					<span class="indicator-pill purple">${__("Awaiting Confirmation")}</span>
					<span>${__("Work done by {0}. Waiting for {1} to confirm.", [`<b>${dept}</b>`, `<b>${req}</b>`])}${link}</span>
					<span class="text-muted">${age}</span>
				</div>`,
				"purple"
			);
		};
		if (!frm.doc.work_order_completion) return show(null);
		frappe.db
			.get_value("Work Order Completion", frm.doc.work_order_completion, "confirmation_since")
			.then((r) => show((r.message || {}).confirmation_since))
			.catch(() => show(null));
		return;
	}

	if (status === "Pending Approval") {
		const show = (since) => {
			const age = since ? " · " + __("waiting since {0}", [frappe.datetime.prettyDate(since)]) : "";
			frm.dashboard.set_headline_alert(
				`<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
					<span class="indicator-pill orange">${__("Awaiting Approval")}</span>
					<span>${__("Work done by {0}. Waiting for the approver.", [`<b>${dept}</b>`])}</span>
					<span class="text-muted">${age}</span>
				</div>`,
				"orange"
			);
		};
		if (!frm.doc.work_order_completion) return show(null);
		frappe.db
			.get_value("Work Order Completion", frm.doc.work_order_completion, ["pending_since", "completion_date", "completion_time"])
			.then((r) => {
				const c = r.message || {};
				show(c.pending_since || (c.completion_date ? `${c.completion_date} ${c.completion_time || "00:00:00"}` : null));
			})
			.catch(() => show(null));
		return;
	}

	const prio = frm.doc.priority || "Normal";
	const color = { Normal: "blue", Urgent: "orange", Emergency: "red" }[prio] || "blue";
	frm.dashboard.set_headline_alert(
		`<div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
			<span class="indicator-pill ${color}">${__(prio)}</span>
			<span>${__("Pending with {0}", [`<b>${dept}</b>`])}</span>
			<span class="text-muted">· ${__(status)}</span>
		</div>`,
		color
	);
}


/* ---------- Submit se pehle assign: popup ke andar hi assign karein ---------- */
frappe.ui.form.on("Work Order Slip", {
    before_submit(frm) {
        const assigned = (frm.get_docinfo().assignments || []).length
            || JSON.parse(frm.doc._assign || "[]").length;
        if (assigned) return;

        frappe.validated = false; // submit roko, pehle assign
        wos_assign_dialog(frm);
    },
});

function wos_assign_dialog(frm) {
    const esc = frappe.utils.escape_html;
    const prio = frm.doc.priority || "Normal";
    const prio_color = { Normal: "green", Urgent: "orange", Emergency: "red" }[prio] || "gray";
    const todo_priority = prio === "Normal" ? "Medium" : "High";

    const info = (label, value) => `
        <div style="min-width:0">
            <div style="font-size:11px;color:var(--text-muted);text-transform:uppercase;letter-spacing:.04em">${label}</div>
            <div style="font-weight:600;color:var(--text-color);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(value || "—")}</div>
        </div>`;

    const d = new frappe.ui.Dialog({
        title: __("Assign before submitting"),
        size: "large",
        fields: [
            {
                fieldtype: "HTML",
                fieldname: "intro",
                options: `
                    <div style="display:flex;gap:12px;align-items:flex-start;padding:12px 14px;margin-bottom:12px;
                                border-radius:10px;background:var(--subtle-accent,#f4f5f6);border:1px solid var(--border-color)">
                        <div style="flex:none;width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;
                                    background:var(--blue-100,#dbeafe);color:var(--blue-600,#2563eb);font-size:17px">&#128100;</div>
                        <div style="flex:1;min-width:0">
                            <div style="font-weight:600;color:var(--text-color)">${__("This work order is not assigned to anyone yet")}</div>
                            <div style="color:var(--text-muted);font-size:13px;margin-top:2px">
                                ${__("Choose who will do this work. The slip will be submitted right after assigning.")}
                            </div>
                        </div>
                        <span class="indicator-pill ${prio_color}" style="flex:none">${esc(prio)}</span>
                    </div>
                    <div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;padding:0 2px 6px">
                        ${info(__("Slip"), frm.doc.name)}
                        ${info(__("Department"), frm.doc.requesting_department)}
                        ${info(__("Machine"), frm.doc.machine_name)}
                        ${info(__("Assigned Dept."), frm.doc.assigned_department)}
                    </div>`,
            },
            { fieldtype: "Section Break" },
            {
                fieldtype: "MultiSelectPills",
                fieldname: "assign_to",
                label: __("Assign To"),
                reqd: 1,
                description: __("Type a name and pick one or more users."),
                get_data: (txt) => frappe.db.get_link_options("User", txt, { user_type: "System User", enabled: 1 }),
            },
            {
                fieldtype: "Check",
                fieldname: "assign_to_me",
                label: __("Assign to me"),
                change() {
                    const f = d.fields_dict.assign_to;
                    const me = frappe.session.user;
                    let v = f.get_value() || [];
                    v = d.get_value("assign_to_me") ? [...new Set([...v, me])] : v.filter((u) => u !== me);
                    f.set_value(v);
                },
            },
            { fieldtype: "Column Break" },
            {
                fieldtype: "Date",
                fieldname: "date",
                label: __("Complete By"),
                description: __("Optional"),
            },
            { fieldtype: "Section Break" },
            {
                fieldtype: "Small Text",
                fieldname: "comment",
                label: __("Note for the assignee"),
                description: __("Optional — any instruction for the person doing the work."),
            },
        ],
        primary_action_label: __("Assign & Submit"),
        primary_action(values) {
            const users = values.assign_to || [];
            if (!users.length) {
                frappe.msgprint({ title: __("Select a user"), message: __("Please choose at least one person to assign."), indicator: "orange" });
                return;
            }
            d.get_primary_btn().prop("disabled", true);
            frappe.call({
                method: "frappe.desk.form.assign_to.add",
                args: {
                    doctype: frm.doctype,
                    name: frm.doc.name,
                    assign_to: users,
                    date: values.date,
                    priority: todo_priority,
                    description: values.comment || __("Work Order {0}", [frm.doc.name]),
                },
                freeze: true,
                freeze_message: __("Assigning..."),
            }).then(() => {
                d.hide();
                frappe.show_alert({ message: __("Assigned. Submitting..."), indicator: "green" });
                return frm.reload_doc().then(() => frm.save("Submit"));
            }).catch(() => d.get_primary_btn().prop("disabled", false));
        },
        secondary_action_label: __("Cancel"),
        secondary_action() {
            d.hide();
        },
    });

    d.show();
}


/* ---------- Aik button: "Submit Slip" (save + submit aik click mein) ----------
   Log slip save kar ke chhor dete the (Draft) aur woh assigned department tak pohanchti hi nahi thi.
   Ab Draft slip par sirf aik button hai: pehle save, phir submit. Submit wala assign popup waisa hi chalta hai. */
frappe.ui.form.on("Work Order Slip", {
	refresh(frm) {
		wos_patch_primary(frm);
		wos_one_click_submit(frm);
	},
});

function wos_patch_primary(frm) {
	// Frappe har tabdeeli par button dobara "Save" bana deta hai; us ke baad hamara button wapas lagao
	const tb = frm.toolbar;
	if (!tb || tb.wos_patched || typeof tb.set_primary_action !== "function") return;
	const original = tb.set_primary_action.bind(tb);
	tb.set_primary_action = function (...args) {
		const out = original(...args);
		wos_one_click_submit(frm);
		return out;
	};
	tb.wos_patched = true;
}

function wos_one_click_submit(frm) {
	if (frm.doctype !== "Work Order Slip" || frm.doc.docstatus !== 0) return;
	if (frm.hidden || frm.page.current_view_name === "print") return; // print view keeps its own button
	if (!(frm.perm && frm.perm[0] && frm.perm[0].submit)) return; // submit ki ijazat na ho to normal Save
	frm.page.set_primary_action(__("Submit Slip"), () => {
		if (frm.is_new() || frm.is_dirty()) {
			frm.save().then(() => {
				if (frm.doc.docstatus === 0 && !frm.is_dirty()) frm.savesubmit();
			});
		} else {
			frm.savesubmit();
		}
	});
}
