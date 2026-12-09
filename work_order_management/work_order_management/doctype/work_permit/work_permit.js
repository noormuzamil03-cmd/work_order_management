// Work Permit (same as the bilingual HTML form)
// - tracker chips: Details · Safety checks · Sign-offs · Close-out with "done/required"; a chip opens that part
// - English / اردو button; in Urdu the text boxes type Urdu (phonetic keyboard), values of selects stay English
const WP_UR = {
 "sections": {
  "header_section": [
   "ورک پرمٹ (تحریری اجازت نامہ)",
   "اے ٹی ایس سنتھیٹک (پرائیویٹ) لمیٹڈ"
  ],
  "details_section": [
   "1. پرمٹ کی تفصیلات",
   "یہ پرمٹ کس کے لیے ہے اور کتنی دیر تک درست رہے گا۔"
  ],
  "validity_section": [
   "یہ ورک پرمٹ درست ہے",
   null
  ],
  "checks_section": [
   "2. حفاظتی جانچ",
   "کام کی جگہ کی جانچ، سیفٹی فرسٹ کے مطابق۔ ہر جانچ کے لیے ہاں یا نہیں منتخب کریں، یا اگر ضرورت نہ ہو تو لاگو نہیں منتخب کریں۔"
  ],
  "tags_section": [
   "ٹیگ کے اوقات (اختیاری)",
   null
  ],
  "signoff_section": [
   "3. دستخط اور اجازت",
   "سائٹ سپروائزر، اضافی احتیاطی تدابیر اور کام کی اجازت دینے والے دستخط۔"
  ],
  "closeout_section": [
   "4. اختتام",
   "کام ختم ہونے پر بھرا جاتا ہے۔ جگہ کا معائنہ کیا جاتا ہے اور پرمٹ منسوخ کر دیا جاتا ہے۔"
  ],
  "copies_section": [
   "اس ورک پرمٹ کی دستخط شدہ کاپی برائے",
   null
  ]
 },
 "labels": {
  "permit_no": "پرمٹ نمبر",
  "reference_no": "حوالہ نمبر",
  "department": "شعبہ",
  "valid_from": "وقت سے",
  "valid_from_date": "تاریخ سے",
  "valid_until_date": "تاریخ تک",
  "valid_until": "وقت تک",
  "valid_day": "دن",
  "valid_until_work_complete": "کام مکمل ہونے تک درست",
  "permit_issued_to": "پرمٹ جاری کیا گیا بنام",
  "permit_issued_to_name": "نام",
  "site_supervisor_name": "سپروائزر کا نام",
  "site_supervisor_designation": "عہدہ",
  "receiver_department": "وصول کنندہ کا شعبہ",
  "possible_hazards": "ممکنہ خطرات اور ان کی تفصیل",
  "check_6_details": "تفصیل",
  "check_6_safety": "ضروری حفاظتی انتظام",
  "fire_co2": "CO2",
  "fire_dcp": "DCP",
  "fire_afff": "AFFF",
  "site_supervisor": "کام کی جگہ پر متعلقہ شعبے کی طرف سے مقرر کردہ سپروائزر",
  "additional_safety": "اضافی ضروری حفاظتی انتظامات",
  "hse_remarks": "حفاظتی انتظامات پر ریمارکس",
  "work_status": "کام کی حالت",
  "receiver_date": "تاریخ",
  "issuer_date": "تاریخ",
  "receiver_time": "وقت",
  "issuer_time": "وقت",
  "copy_issuer": "جاری کنندہ",
  "copy_receiver": "وصول کنندہ",
  "copy_hse": "ایچ ایس ای ڈیپارٹمنٹ",
  "copy_record": "ریکارڈ",
  "check_1": "1. بجلی کی سپلائی بند کر دی گئی ہے اور برقی آلات وغیرہ ہٹا دیے گئے ہیں۔",
  "check_2": "2. حفاظتی تالے / ٹیگ وغیرہ لگا دیے گئے ہیں۔",
  "check_3": "3. تمام ضروری والوز بند، مقفل اور ٹیگ کر دیے گئے ہیں۔",
  "check_4": "4. متعلقہ جگہ صاف کر دی گئی ہے اور آتش گیر مواد وہاں سے ہٹا دیا گیا ہے۔",
  "check_5": "5. متعلقہ جگہ پر نوٹس / انتباہ لگا دیا گیا ہے۔",
  "check_6": "6. کیا ان کے علاوہ آگ لگنے کا کوئی اور خطرہ ہے؟ اگر ہاں، تو وضاحت کریں اور ضروری حفاظتی انتظامات درج کریں۔",
  "check_7": "7. فائر فائٹر کی ڈیوٹی لگا دی گئی ہے اور ایچ ایس ای شعبے کو مطلع کر دیا گیا ہے۔",
  "sign_production_incharge": "دستخط · پروڈکشن انچارج",
  "sign_permit_issuer": "دستخط · پرمٹ جاری کنندہ",
  "sign_maintenance_incharge": "دستخط · مینٹیننس انچارج",
  "sign_permit_receiver": "دستخط · پرمٹ وصول کنندہ",
  "sign_hse_incharge": "دستخط · ایچ ایس ای انچارج",
  "sign_receiver_closeout": "دستخط · پرمٹ وصول کنندہ",
  "sign_issuer_closeout": "دستخط · پرمٹ جاری کنندہ"
 },
 "options": {
  "Yes": "ہاں",
  "No": "نہیں",
  "N/A": "لاگو نہیں",
  "Monday": "پیر",
  "Tuesday": "منگل",
  "Wednesday": "بدھ",
  "Thursday": "جمعرات",
  "Friday": "جمعہ",
  "Saturday": "ہفتہ",
  "Sunday": "اتوار",
  "Work complete": "کام مکمل",
  "Work incomplete": "کام نامکمل"
 },
 "notes": {
  "declaration_1": [
   "اقرار نامہ",
   "اقرار کیا جاتا ہے کہ کام کی جگہ کا اچھی طرح معائنہ کر لیا گیا ہے اور اب یہاں بغیر کسی خطرے کے کام کیا جا سکتا ہے۔ کام مکمل ہونے کے بعد متاثرہ جگہ کی صفائی کرنا اور متعلقہ شعبے کو اطلاع دے کر اس سے کلیئرنس حاصل کرنا میری ذمہ داری ہوگی۔"
  ],
  "declaration_2": [
   "کام کی تکمیل پر",
   "اقرار کیا جاتا ہے کہ کام مکمل ہونے یا نامکمل رہنے کی صورت میں کام کی جگہ کا اچھی طرح معائنہ کر لیا گیا ہے۔ متاثرہ جگہ مکمل طور پر صاف ہے اور یہاں پروڈکشن محفوظ طریقے سے دوبارہ شروع کی جا سکتی ہے۔ یہ پرمٹ منسوخ کیا جاتا ہے۔"
  ],
  "hse_statement": "میں نے حفاظتی انتظامات کے حوالے سے کام کی جگہ کا معائنہ کر لیا ہے۔"
 },
 "chips": [
  "تفصیلات",
  "حفاظتی جانچ",
  "دستخط",
  "اختتام"
 ]
};
const WP_KEY = "ats-work-permit-lang-v1";
const WP_EN_CHIPS = ["Details", "Safety checks", "Sign-offs", "Close-out"];
const WP_TABS = ["details_tab", "checks_tab", "signoffs_tab", "closeout_tab"];
const WP_EN_NOTE = {
	declaration_1: ["Declaration", "I declare that I have checked the work area thoroughly and the work can now be carried out here without hazard. I am responsible for cleaning the affected area once the work is complete, and for informing the concerned department and getting its clearance."],
	declaration_2: ["Upon work completion", "I declare that, on completion or non-completion of the work, I have checked the work area thoroughly. The affected area is completely clean and production can safely restart here. This permit is cancelled."],
	hse_statement: "I have inspected the work site with regard to safety arrangements.",
};
// required items per part (same list as the HTML form)
const WP_REQ = [
	["department", "valid_from_date", "valid_from", "valid_until_date", "valid_until", "valid_day", "receiver_department", "possible_hazards"],
	["check_1", "check_2", "check_3", "check_4", "check_5", "check_6", "check_7"],
	["permit_issued_to", "site_supervisor"],
	["tag_ft", "tag_lt", "work_status"],
];

// ------------------------------------------------------------------ workflow: whose action is it
const WP_STEPS = [
	["Draft", "Production", "تیاری", "پروڈکشن"],
	["Issued", "Receiver", "جاری", "وصول کنندہ"],
	["Work In Progress", "Receiver", "کام جاری", "وصول کنندہ"],
	["Pending HSE Close-out", "HSE", "ایچ ایس ای", "ایچ ایس ای"],
	["Closed", "Done", "بند", "مکمل"],
];
function wp_short(d) { return (d || "-").replace(/ - [^-]+$/, ""); }
function wp_turn(frm) {
	const d = frm.doc, st = d.workflow_state || "Draft";
	const map = {
		"Draft": __("Production ({0}) to complete the form and issue the permit", [wp_short(d.department)]),
		"Issued": __("Receiver ({0}) to assign an employee and accept the permit", [wp_short(d.receiver_department)]),
		"Work In Progress": __("Work in progress. Production will click 'Work Done - Call HSE' when finished"),
		"Pending HSE Close-out": __("HSE to record FT, LT and the close-out, then close the permit"),
		"Closed": __("This permit is closed"),
		"Cancelled": __("This permit has been cancelled"),
	};
	return map[st] || "";
}
const WP_TAB_OF = { "Draft": "details_tab", "Issued": "signoffs_tab", "Work In Progress": "signoffs_tab",
	"Pending HSE Close-out": "closeout_tab", "Closed": "closeout_tab", "Cancelled": "details_tab" };
const WP_MAIN = ["Issue Permit", "Accept & Start Work", "Work Done - Call HSE", "Close Permit"];
const WP_TODO = {
	"Draft": "Complete the permit details, validity, receiver department, hazards and the 7 safety checks. Sign, then click 'Issue Permit'.",
	"Issued": "Select the employee carrying out the work and the site supervisor, sign, then click 'Accept & Start Work'.",
	"Work In Progress": "When the work is finished, click 'Work Done - Call HSE'. HSE will be notified automatically.",
	"Pending HSE Close-out": "Send an employee to site: record FT, LT and the HSE employee, select the work status (complete / incomplete), then click 'Close Permit'. To void the permit, click 'Cancel Permit'.",
};

// party responsible at this step (with department)
function wp_party(frm) {
	const d = frm.doc;
	return {
		"Draft": __("Production") + " (" + wp_short(d.department) + ")",
		"Issued": __("Receiver") + " (" + wp_short(d.receiver_department) + ")",
		"Work In Progress": __("Production / Receiver"),
		"Pending HSE Close-out": __("HSE"),
	}[d.workflow_state || "Draft"] || "";
}

function wp_status(frm) {
	let $bar = $(frm.wrapper).find(".wp-steps");
	if (!$bar.length) {
		const $anchor = $(frm.wrapper).find(".wp-colors");
		if (!$anchor.length) return;
		$bar = $(`<div class="wp-steps"></div>`).insertBefore($anchor);
	}
	if (frm.is_new()) { $bar.hide(); return; }
	const ur = wp_lang() === "ur";
	const st = frm.doc.workflow_state || "Draft";
	const idx = st === "Cancelled" ? -1 : WP_STEPS.findIndex((x) => x[0] === st);
	const steps = WP_STEPS.map((x, i) => `<div class="wp-step ${i < idx ? "done" : ""} ${i === idx ? "now" : ""}">
		<span class="n">${i < idx ? "&#10003;" : i + 1}</span><span class="l">${wp_esc(ur ? x[2] : __(x[0]))}<small>${wp_esc(ur ? x[3] : __(x[1]))}</small></span></div>`).join('<i class="wp-step-line"></i>');
	const expired = frm.doc.__onload && frm.doc.__onload.expired;
	$bar.show().attr("dir", ur ? "rtl" : "ltr").html(`<div class="wp-steps-row">${steps}</div><div class="wp-task"></div>`);

	// "Your action" if the user has actions at this step, otherwise who it is awaiting
	frappe.xcall("frappe.model.workflow.get_transitions", { doc: frm.doc }).then((tr) => {
		const actions = (tr || []).map((t) => t.action);
		const main = WP_MAIN.find((a) => actions.includes(a));
		const mine = !!main && !["Closed", "Cancelled"].includes(st);
		const $t = $bar.find(".wp-task").toggleClass("mine", mine).toggleClass("x", st === "Cancelled");
		const reason = frm.doc.return_reason && ["Draft", "Work In Progress"].includes(st)
			? `<div class="wp-back">&#8617; ${__("Sent back")}: ${wp_esc(frm.doc.return_reason)}</div>` : "";
		$t.html(`
			<div class="wp-task-txt">
				${expired ? `<b class="wp-exp">${__("EXPIRED")}</b>` : ""}
				${(() => { const v = wp_validity(frm); return v ? `<span class="wp-val ${v.cls}">&#9719; ${wp_esc(v.text)}</span>` : ""; })()}
				<b>${mine ? __("Your action") + " · " + wp_esc(wp_party(frm)) : (["Closed", "Cancelled"].includes(st) ? __(st) : __("Awaiting") + " · " + wp_esc(wp_party(frm)))}</b>
				<span>${wp_esc(mine ? __(WP_TODO[st] || "") : wp_turn(frm))}</span>
				${reason}
			</div>
			<div class="wp-task-btns">
				${actions.filter((a) => a !== main).map((a) => `<button class="btn btn-sm ${a.startsWith("Cancel") ? "btn-danger" : "btn-default"}" data-act="${wp_esc(a)}">${wp_esc(__(a))}</button>`).join("")}
				${main ? `<button class="btn btn-sm btn-primary" data-act="${wp_esc(main)}">${wp_esc(__(main))} &rarr;</button>` : ""}
			</div>`);
		$t.find("[data-act]").on("click", (e) => wp_do(frm, $(e.currentTarget).data("act")));
		// hide Frappe's "Actions" dropdown; buttons are shown here
		$(frm.page.wrapper).find(".page-actions .actions-btn-group").toggle(!actions.length);
	}).catch(() => {});

	// open the responsible party's tab automatically (first load only)
	if (frm._wp_tab_for !== frm.doc.name + st) {
		frm._wp_tab_for = frm.doc.name + st;
		const tab = (frm.layout.tabs || []).find((x) => x.df && x.df.fieldname === WP_TAB_OF[st]);
		if (tab && tab.set_active && !tab.hidden) setTimeout(() => tab.set_active(), 0);
	}
}

// workflow action: ask reason (Send Back/Cancel), save if dirty, then apply
async function wp_do(frm, action) {
	frm.selected_workflow_action = action;
	try {
		if (action === "Send Back") await wp_ask_reason(frm, __("Reason for sending back"));
		else if (action === "Cancel Permit") await wp_ask_reason(frm, __("Reason for cancellation"));
		if (frm.is_dirty()) await frm.save();
	} catch (e) { return; }
	frappe.dom.freeze(__("{0}…", [__(action)]));
	frappe.xcall("frappe.model.workflow.apply_workflow", { doc: frm.doc, action })
		.then((doc) => { frappe.model.sync(doc); frm.refresh(); frappe.show_alert({ message: __("{0}: {1}", [__(action), __(doc.workflow_state)]), indicator: "green" }); })
		.finally(() => frappe.dom.unfreeze());
}

// "Send Back" / "Cancel": prompt for a reason (required on the server)
function wp_ask_reason(frm, title) {
	return new Promise((resolve, reject) => {
		const d = new frappe.ui.Dialog({
			title,
			fields: [{ fieldname: "reason", fieldtype: "Small Text", label: __("Reason"), reqd: 1 }],
			primary_action_label: __("Send"),
			primary_action(v) {
				frm.doc.return_reason = v.reason;  // set on the doc so it is saved with the workflow action
				d.hide();
				resolve();
			},
		});
		d.onhide = () => { if (!frm.doc.return_reason) reject(); };
		frm.doc.return_reason = "";
		d.show();
	});
}
// phonetic Urdu keyboard (a=ا b=ب ... like the common Urdu phonetic layout)
const WP_KEYS = {
	a: "ا", b: "ب", c: "چ", d: "د", e: "ع", f: "ف", g: "گ", h: "ہ", i: "ی", j: "ج", k: "ک", l: "ل", m: "م",
	n: "ن", o: "و", p: "پ", q: "ق", r: "ر", s: "س", t: "ت", u: "ئ", v: "ط", w: "و", x: "ش", y: "ے", z: "ز",
	A: "آ", C: "ث", D: "ڈ", E: "ٰ", G: "غ", H: "ح", I: "ِ", J: "ض", K: "خ", N: "ں", O: "ۃ", P: "ُ", R: "ڑ",
	S: "ص", T: "ٹ", U: "ء", V: "ظ", W: "ؤ", X: "ژ", Y: "ۓ", Z: "ذ", B: "ھ", F: "َ", L: "ٔ", M: "ّ", Q: "ْ",
	",": "،", ".": "۔", "?": "؟", ";": "؛", "$": "؁",
};
const WP_TYPE_URDU = ["Data", "Small Text", "Text", "Long Text"];

function wp_lang() {
	try { return localStorage.getItem(WP_KEY) === "ur" ? "ur" : "en"; } catch (e) { return "en"; }
}
const wp_esc = (t) => frappe.utils.escape_html(t || "");

// ------------------------------------------------------------------ tracker chips
function wp_done(frm, f) {
	if (f === "valid_until" && frm.doc.valid_until_work_complete) return true;
	const v = frm.doc[f];
	return !!(v && String(v).trim());
}

function wp_chips(frm) { /* purani 4 chips hata di gayin: ab 3 tabs (Production / Receiver / HSE) */ }

function wp_active_tab(frm) {
	const $links = $(frm.wrapper).find(".form-tabs-list .nav-link");
	let idx = 0;
	$links.each((i, a) => { if ($(a).hasClass("active")) idx = i; });
	return idx;
}
function wp_mark_active(frm) {
	setTimeout(() => {
		const a = wp_active_tab(frm);
		$(frm.wrapper).find(".wp-chip").each((i, c) => $(c).toggleClass("on", i === a));
	}, 50);
}

// ------------------------------------------------------------------ permit colour (red / green / yellow / blue)
const WP_COLORS = [["Red", "#E03A3A", "سرخ"], ["Green", "#2FA866", "سبز"], ["Yellow", "#F2B705", "پیلا"], ["Blue", "#2F6FDE", "نیلا"]];

function wp_colors(frm) {
	const ur = wp_lang() === "ur";
	let $bar = $(frm.wrapper).find(".wp-colors");
	if (!$bar.length) {
		const $tabs = $(frm.wrapper).find(".form-tabs-list");
		if (!$tabs.length) return;
		$bar = $(`<div class="wp-colors"></div>`).insertBefore($tabs);
		$bar.on("click", ".wp-color", (e) => {
			if (frm.doc.hse_register) {
				frappe.show_alert({ message: __("The colour is set by HSE Register {0}. To change it, update the HSE Register.", [frm.doc.hse_register]), indicator: "blue" });
				return;
			}
			if (frm.doc.docstatus === 2 || (frm.doc.workflow_state && frm.doc.workflow_state !== "Draft")) return;
			const v = $(e.currentTarget).data("v");
			frm.set_value("permit_color", frm.doc.permit_color === v ? "" : v);
		});
	}
	const sel = frm.doc.permit_color;
	const c = WP_COLORS.find((x) => x[0] === sel);
	$bar.attr("dir", ur ? "rtl" : "ltr").html(
		`<span class="wp-color-l">${ur ? "پرمٹ کا رنگ" : "Permit colour"}</span>` +
		WP_COLORS.map(([v, hex, u]) => `<button type="button" class="wp-color ${sel === v ? "on" : ""}" data-v="${v}"
			style="--c:${hex}" aria-pressed="${sel === v}"><i></i>${ur ? u : v}</button>`).join("") +
		`<span class="wp-color-sel">${c ? (ur ? "منتخب: " + c[2] : "Selected: " + c[0]) : (ur ? "کوئی رنگ منتخب نہیں" : "No colour chosen")}` +
		`${frm.doc.hse_register ? ` · <span class="wp-lock">&#128274; ${wp_esc(ur ? "ایچ ایس ای رجسٹر سے" : "from " + frm.doc.hse_register)}</span>` : ""}</span>`);
	$bar.toggleClass("locked", !!frm.doc.hse_register);
	// the chosen colour also shows as a band on top of the form
	$(frm.wrapper).find(".form-layout").css("border-top", c ? `6px solid ${c[1]}` : "");
}

// ------------------------------------------------------------------ language
function wp_decl(tag, text) {
	return `<div class="wp-decl"><span class="wp-decl-tag">${wp_esc(tag)}</span><p>${wp_esc(text)}</p></div>`;
}

function wp_apply(frm) {
	const ur = wp_lang() === "ur";
	if (!frm.wp_en) {
		frm.wp_en = {};
		frm.meta.fields.forEach((df) => { frm.wp_en[df.fieldname] = { label: df.label, description: df.description, options: df.options }; });
	}
	Object.keys(WP_UR.sections).forEach((f) => {
		const sec = frm.fields_dict[f], en = frm.wp_en[f];
		if (!sec || !en) return;
		const [l, d] = ur ? WP_UR.sections[f] : [en.label, en.description];
		if (sec.head && l) {
			const ind = sec.head.find(".collapse-indicator").detach();
			sec.head.text(l).append(ind);
		}
		if (sec.description_wrapper && d) sec.description_wrapper.text(d);
	});
	Object.keys(WP_UR.labels).forEach((f) => {
		const en = frm.wp_en[f];
		if (!en) return;
		const text = ur ? WP_UR.labels[f] : en.label;
		frm.set_df_property(f, "label", text);
		const fld = frm.get_field(f);
		if (fld && fld.df.fieldtype === "Signature") fld.$wrapper.find(".control-label, .label").first().text(text);
	});
	frm.meta.fields.filter((df) => df.fieldtype === "Select").forEach((df) => {
		const opts = (frm.wp_en[df.fieldname].options || "").split("\n").map((v) => ({ value: v, label: ur ? (WP_UR.options[v] || v) : v }));
		frm.set_df_property(df.fieldname, "options", opts);
	});
	["declaration_1", "declaration_2"].forEach((f) => {
		const [tag, text] = ur ? WP_UR.notes[f] : WP_EN_NOTE[f];
		frm.get_field(f) && frm.get_field(f).$wrapper.html(wp_decl(tag, text));
	});
	const st = frm.get_field("hse_statement");
	if (st) st.$wrapper.html(`<p class="wp-stmt">&#10003; ${wp_esc(ur ? WP_UR.notes.hse_statement : WP_EN_NOTE.hse_statement)}</p>`);
	$(frm.wrapper).find(".form-layout").attr("dir", ur ? "rtl" : "ltr").toggleClass("wp-ur", ur);
	// text boxes: Urdu typing + right-to-left
	frm.meta.fields.filter((df) => WP_TYPE_URDU.includes(df.fieldtype)).forEach((df) => {
		const fld = frm.get_field(df.fieldname);
		if (!fld || !fld.$input) return;
		fld.$input.attr({ dir: ur ? "rtl" : "auto", lang: ur ? "ur" : "en" }).toggleClass("wp-type-ur", ur);
	});
	wp_chips(frm);
	wp_colors(frm);
	wp_status(frm);
	wp_extras(frm);
	wp_checks_lang(frm);
}

function wp_keyboard(frm) {
	if (frm.wp_keys_bound) return;
	frm.wp_keys_bound = true;
	$(frm.wrapper).on("keydown", "input.wp-type-ur, textarea.wp-type-ur", (e) => {
		if (e.ctrlKey || e.altKey || e.metaKey || e.key.length !== 1) return;
		const ch = WP_KEYS[e.key];
		if (!ch) return;
		e.preventDefault();
		if (!document.execCommand("insertText", false, ch)) {   // fallback
			const el = e.target, s = el.selectionStart, t = el.selectionEnd;
			el.value = el.value.slice(0, s) + ch + el.value.slice(t);
			el.selectionStart = el.selectionEnd = s + ch.length;
			$(el).trigger("input");
		}
	});
}


// ------------------------------------------------------------------ safety checks: Yes / No / N/A buttons
const WP_CHECKS = ["check_1", "check_2", "check_3", "check_4", "check_5", "check_6", "check_7"];

// Safety checks have their own EN / اردو switch (starts with the form language)
function wp_chk_ur(frm) {
	return frm._wp_chk_lang ? frm._wp_chk_lang === "ur" : wp_lang() === "ur";
}
function wp_checks_lang(frm) {
	const ur = wp_chk_ur(frm);
	const sec = frm.fields_dict.checks_section, en = frm.wp_en && frm.wp_en.checks_section;
	if (sec && en) {
		const [l, d] = ur ? WP_UR.sections.checks_section : [en.label, en.description];
		if (sec.head && l) {
			const ind = sec.head.find(".collapse-indicator").detach();
			sec.head.text(l).append(ind);
			const $t = $(`<span class="wp-tl"><button type="button" data-l="en" class="${ur ? "" : "on"}">EN</button><button type="button" data-l="ur" class="${ur ? "on" : ""}">اردو</button></span>`);
			$t.on("click", "button", (e) => {
				e.preventDefault();
				e.stopPropagation();   // do not collapse the section
				frm._wp_chk_lang = $(e.currentTarget).data("l");
				wp_checks_lang(frm);
			});
			sec.head.append($t);
		}
		if (sec.description_wrapper && d) sec.description_wrapper.text(d);
		if (sec.wrapper) sec.wrapper.attr("dir", ur ? "rtl" : "ltr").toggleClass("wp-ur", ur);
	}
	WP_CHECKS.concat(["check_6_details", "check_6_safety"]).forEach((f) => {
		const e = frm.wp_en && frm.wp_en[f];
		if (!e || !WP_UR.labels[f]) return;
		frm.set_df_property(f, "label", ur ? WP_UR.labels[f] : e.label);
	});
	wp_check_pills(frm);
}

function wp_check_pills(frm) {
	const ur = wp_chk_ur(frm);
	WP_CHECKS.forEach((f) => {
		const fld = frm.get_field(f);
		if (!fld || !fld.$wrapper) return;
		fld.$wrapper.find(".wp-pills").remove();
		const editable = fld.disp_status === "Write";
		const v = frm.doc[f] || "";
		// check 6 is inverted: "Yes" means a hazard exists
		const bad = f === "check_6" ? "Yes" : "No";
		const $p = $(`<div class="wp-pills ${editable ? "" : "ro"}">${["Yes", "No", "N/A"].map((o) =>
			`<button type="button" class="wp-pill ${v === o ? "on" : ""} ${o === bad ? "bad" : o === "N/A" ? "na" : "good"}" data-v="${o}" ${editable ? "" : "disabled"}>${wp_esc(ur ? (WP_UR.options[o] || o) : __(o))}</button>`).join("")}</div>`);
		fld.$wrapper.addClass("wp-has-pills").find(".control-input-wrapper").first().after($p);
		$p.on("click", ".wp-pill", (e) => {
			const o = $(e.currentTarget).data("v");
			frm.set_value(f, frm.doc[f] === o ? "" : o);
		});
	});
}

// ------------------------------------------------------------------ validity: kitna waqt baqi
function wp_validity(frm) {
	const d = frm.doc;
	if (d.valid_until_work_complete) return { text: __("Valid until the work is complete"), cls: "ok" };
	const from_date = d.valid_from_date || d.permit_date;
	if (!d.valid_until || !from_date) return null;
	const start = moment(`${from_date} ${d.valid_from || "00:00:00"}`);
	let end = moment(`${d.valid_until_date || from_date} ${d.valid_until}`);
	if (!d.valid_until_date && !end.isAfter(start)) end = end.add(1, "day");
	const fmt = (m) => m.format("DD-MM HH:mm");
	const range = `${fmt(start)} – ${fmt(end)}`;
	if (!["Issued", "Work In Progress"].includes(d.workflow_state)) return { text: __("Valid {0}", [range]), cls: "" };
	const mins = end.diff(moment(), "minutes");
	const dur = (m) => (m >= 60 ? Math.floor(m / 60) + "h " + (m % 60) + "m" : m + "m");
	if (mins < 0) return { text: __("Expired {0} ago ({1})", [dur(-mins), range]), cls: "bad" };
	return { text: __("{0} left (valid {1})", [dur(mins), range]), cls: mins < 60 ? "warn" : "ok" };
}

// ------------------------------------------------------------------ summary (production's part at a glance for receiver / HSE)
function wp_summary_html(frm, for_hse) {
	const d = frm.doc;
	const ans = (f) => {
		const v = d[f] || "-", bad = f === "check_6" ? v === "Yes" : v === "No";
		return `<span class="wp-ans ${bad ? "bad" : v === "Yes" || (f === "check_6" && v === "No") ? "good" : "na"}">${wp_esc(__(v))}</span>`;
	};
	const label = (f) => wp_esc((frm.wp_en && frm.wp_en[f] && frm.wp_en[f].label) || f);
	const val = wp_validity(frm);
	const row = (k, v) => (v ? `<div class="k">${wp_esc(k)}</div><div class="v">${v}</div>` : "");
	return `<div class="wp-sum">
		<div class="wp-sum-grid">
			${row(__("Area"), wp_esc(d.hse_area || "-") + (d.hse_register ? ` <span class="text-muted">· ${wp_esc(d.hse_register)}</span>` : ""))}
			${row(__("Department"), `${wp_esc(wp_short(d.department))} &rarr; <b>${wp_esc(wp_short(d.receiver_department))}</b>`)}
			${row(__("Validity"), val ? `<span class="wp-val ${val.cls}">${wp_esc(val.text)}</span>` : "")}
			${row(__("Issue time (IT)"), wp_esc((d.tag_it || "").slice(0, 5)))}
			${for_hse ? row(__("Employee"), wp_esc(d.permit_issued_to_name || d.permit_issued_to || "")) : ""}
			${for_hse ? row(__("Supervisor"), wp_esc(d.site_supervisor_name || "")) : ""}
		</div>
		${d.possible_hazards ? `<div class="wp-sum-h"><b>${__("Hazards")}</b><p>${wp_esc(d.possible_hazards)}</p></div>` : ""}
		<div class="wp-sum-checks">${WP_CHECKS.map((f) => `<div class="c"><span>${label(f)}</span>${ans(f)}</div>`).join("")}</div>
		${d.checks_remarks ? `<div class="wp-sum-h warn"><b>${__("Reason for 'No'")}</b><p>${wp_esc(d.checks_remarks)}</p></div>` : ""}
		${d.check_6 === "Yes" ? `<div class="wp-sum-h"><b>${__("Fire extinguisher")}</b><p>${wp_esc([d.fire_co2 ? "CO2" : "", d.fire_dcp ? "DCP" : "", d.fire_afff ? "AFFF" : ""].filter(Boolean).join(", ") || "-")}</p></div>` : ""}
		${d.additional_safety ? `<div class="wp-sum-h"><b>${__("Additional safety")}</b><p>${wp_esc(d.additional_safety)}</p></div>` : ""}
	</div>`;
}

// ------------------------------------------------------------------ timeline (who did what, when, and how long it took)
function wp_timeline_html(frm) {
	const d = frm.doc, names = (d.__onload && d.__onload.user_names) || {};
	const who = (u) => (u ? wp_esc(names[u] || u) : "");
	const steps = [
		[__("Permit created"), d.creation, d.owner],
		[__("Issued to receiver"), d.issued_on, d.issued_by],
		[__("Accepted, work started"), d.accepted_on, d.accepted_by],
		[__("Work done, HSE called"), d.work_done_on, d.work_done_by],
		[d.workflow_state === "Cancelled" ? __("Cancelled by HSE") : __("Closed by HSE"), d.closed_on, d.closed_by],
	].filter((x) => x[1]);
	const gap = (a, b) => {
		const m = Math.max(0, moment(b).diff(moment(a), "minutes"));
		return m >= 1440 ? Math.floor(m / 1440) + "d " + Math.floor((m % 1440) / 60) + "h" : m >= 60 ? Math.floor(m / 60) + "h " + (m % 60) + "m" : m + "m";
	};
	return `<div class="wp-tl">${steps.map((x, i) => `
		<div class="wp-tl-i">
			<span class="dot"></span>
			<div><b>${x[0]}</b><div class="text-muted">${wp_esc(frappe.datetime.str_to_user(x[1]).slice(0, 16))}${x[2] ? " · " + who(x[2]) : ""}
			${i ? `<span class="wp-tl-gap">+${gap(steps[i - 1][1], x[1])}</span>` : ""}</div></div>
		</div>`).join("")}
		${d.closed_on && d.issued_on ? `<div class="wp-tl-total">${__("Issue to close")}: <b>${gap(d.issued_on, d.closed_on)}</b></div>` : ""}
	</div>`;
}


// ------------------------------------------------------------------ text boxes: English / اردو
// Selecting Urdu switches the box to RTL and the keyboard types phonetic Urdu
// (a=ا b=ب p=پ t=ت T=ٹ ... ). No Windows Urdu keyboard needed.
const WP_TEXT_FIELDS = ["possible_hazards", "checks_remarks", "additional_safety", "hse_remarks"];
const WP_URDU_KEYS = {
	a: "ا", A: "آ", b: "ب", B: "ب", c: "چ", C: "ث", d: "د", D: "ڈ", e: "ع", E: "ٰ", f: "ف", F: "ف",
	g: "گ", G: "غ", h: "ح", H: "ھ", i: "ی", I: "ِ", j: "ج", J: "ض", k: "ک", K: "خ", l: "ل", L: "ل",
	m: "م", M: "م", n: "ن", N: "ں", o: "ہ", O: "ۃ", p: "پ", P: "ُ", q: "ق", Q: "ق", r: "ر", R: "ڑ",
	s: "س", S: "ص", t: "ت", T: "ٹ", u: "ء", U: "ئ", v: "ط", V: "ظ", w: "و", W: "ؤ", x: "ش", X: "ژ",
	y: "ے", Y: "ي", z: "ز", Z: "ذ", ",": "،", ".": "۔", "?": "؟", ";": "؛",
};
const WP_HAS_URDU = /[؀-ۿ]/;

function wp_text_lang(frm) {
	frm._wp_tl = frm._wp_tl || {};
	WP_TEXT_FIELDS.forEach((f) => {
		const fld = frm.get_field(f);
		if (!fld || !fld.$wrapper || !fld.$input) return;
		// first load: detect from existing text, otherwise use the form language
		if (!(f in frm._wp_tl)) frm._wp_tl[f] = WP_HAS_URDU.test(frm.doc[f] || "") || wp_lang() === "ur";
		const ur = frm._wp_tl[f];
		const editable = fld.disp_status === "Write";
		const $label = fld.$wrapper.find(".control-label").first();
		$label.find(".wp-tl").remove();
		if (editable) {
			$label.append(`<span class="wp-tl"><button type="button" data-l="en" class="${ur ? "" : "on"}">EN</button><button type="button" data-l="ur" class="${ur ? "on" : ""}">اردو</button></span>`);
			$label.find(".wp-tl button").on("click", (e) => {
				e.preventDefault();
				e.stopPropagation();
				frm._wp_tl[f] = $(e.currentTarget).data("l") === "ur";
				wp_text_lang(frm);
				fld.$input.trigger("focus");
			});
		}
		fld.$input.toggleClass("wp-urdu", ur).attr("dir", ur ? "rtl" : "auto")
			.attr("placeholder", ur && editable ? "یہاں اردو میں لکھیں (a=ا b=ب p=پ t=ت …)" : "");
		fld.$wrapper.find(".control-value, .like-disabled-input").css("unicode-bidi", "plaintext");
		fld.$input.off("keydown.wpur").on("keydown.wpur", (e) => {
			if (!frm._wp_tl[f] || e.ctrlKey || e.metaKey || e.altKey) return;
			const ch = WP_URDU_KEYS[e.key];
			if (!ch) return;
			e.preventDefault();
			const el = e.currentTarget;
			if (!document.execCommand || !document.execCommand("insertText", false, ch)) {
				const a = el.selectionStart, b = el.selectionEnd;
				el.setRangeText(ch, a, b, "end");
				el.dispatchEvent(new Event("input", { bubbles: true }));
			}
		});
	});
}

function wp_extras(frm) {
	wp_check_pills(frm);
	wp_text_lang(frm);
	const r = frm.get_field("recv_summary"), h = frm.get_field("hse_summary"), t = frm.get_field("timeline_html");
	if (r && r.$wrapper) r.$wrapper.html(wp_summary_html(frm, false));
	if (h && h.$wrapper) h.$wrapper.html(wp_summary_html(frm, true));
	if (t && t.$wrapper) t.$wrapper.html(wp_timeline_html(frm));
}

const WP_STYLE = `
	.wp-hide-tabs{display:none!important}
	.wp-chips{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;padding:12px 15px;background:var(--card-bg);
		border-bottom:1px solid var(--border-color);position:sticky;top:var(--navbar-height,48px);z-index:3}
	.wp-chip{display:flex;align-items:center;gap:10px;padding:8px 10px;border-radius:12px;border:1.5px solid transparent;
		background:var(--control-bg);color:var(--text-color);text-align:start;min-width:0;cursor:pointer}
	.wp-chip:hover{border-color:var(--border-color)}
	.wp-chip.on{border-color:var(--primary,var(--text-color))}
	.wp-chip .cn{flex:none;width:26px;height:26px;border-radius:50%;display:grid;place-items:center;font-size:12px;font-weight:600;
		background:var(--card-bg);border:1.5px solid var(--border-color)}
	.wp-chip.done .cn{background:#3FBF77;border-color:#3FBF77;color:#fff}
	.wp-chip .ct{display:grid;min-width:0;line-height:1.25}
	.wp-chip .ct b{font-size:13px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
	.wp-chip .ct small{font-size:11px;color:var(--text-muted);font-variant-numeric:tabular-nums}
	@media (max-width:640px){.wp-chip{flex-direction:column;align-items:flex-start;gap:4px}.wp-chip .ct b{font-size:12px}}
	.wp-colors{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:12px 15px 0;background:var(--card-bg)}
	.wp-colors.locked .wp-color{cursor:not-allowed} .wp-colors.locked .wp-color:not(.on){opacity:.45}
	.wp-lock{font-weight:600}
	.wp-color-l{font-size:13px;font-weight:600;color:var(--text-muted);margin-inline-end:4px}
	.wp-color{display:inline-flex;align-items:center;gap:8px;padding:6px 14px 6px 8px;border-radius:999px;cursor:pointer;
		border:2px solid var(--border-color);background:var(--control-bg);color:var(--text-color);font-weight:600;font-size:13px}
	.wp-color i{width:20px;height:20px;border-radius:50%;background:var(--c);display:grid;place-items:center}
	.wp-color.on{border-color:var(--c);background:color-mix(in srgb,var(--c) 16%,var(--card-bg))}
	.wp-color.on i::after{content:"\\2713";color:#fff;font-size:12px;font-style:normal;font-weight:700}
	.wp-color-sel{font-size:13px;color:var(--text-muted);margin-inline-start:auto}
	.wp-steps{padding:14px 15px 4px;background:var(--card-bg)}
	.wp-steps-row{display:flex;align-items:center;gap:6px}
	.wp-step{display:flex;align-items:center;gap:7px;flex:none;color:var(--text-muted);font-size:12.5px;font-weight:600}
	.wp-step .n{width:24px;height:24px;border-radius:50%;display:grid;place-items:center;font-size:12px;border:1.5px solid var(--border-color);background:var(--control-bg)}
	.wp-step.done{color:var(--text-color)} .wp-step.done .n{background:#3FBF77;border-color:#3FBF77;color:#fff}
	.wp-step.now{color:var(--text-color)} .wp-step.now .n{background:var(--primary,#2F6FDE);border-color:var(--primary,#2F6FDE);color:#fff}
	.wp-step-line{flex:1;height:2px;min-width:12px;background:var(--border-color)}
	.wp-step .l{display:grid;line-height:1.2} .wp-step .l small{font-weight:400;font-size:11px;color:var(--text-muted)}
	.wp-task{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-top:12px;padding:12px 14px;
		border-radius:12px;background:var(--control-bg);border:1.5px solid var(--border-color)}
	.wp-task.mine{border-color:var(--primary,#2F6FDE);background:color-mix(in srgb,var(--primary,#2F6FDE) 8%,var(--card-bg))}
	.wp-task.x{opacity:.75}
	.wp-task-txt{display:grid;gap:3px;font-size:13px;min-width:0;flex:1}
	.wp-task-txt b{font-size:14px}
	.wp-task-txt span{color:var(--text-muted)}
	.wp-task.mine .wp-task-txt span{color:var(--text-color)}
	.wp-task-btns{display:flex;gap:8px;flex-wrap:wrap}
	.wp-back{margin-top:4px;color:#C0392B;font-weight:600}
	.wp-tl{display:inline-flex!important;flex-direction:row;width:auto!important;margin-inline-start:10px;border:1px solid var(--border-color);border-radius:7px;overflow:hidden;vertical-align:middle}
	.wp-tl button{display:inline-block!important;width:auto!important;flex:none;border:0;background:transparent;color:var(--text-muted);font-size:11.5px;font-weight:600;padding:2px 10px;line-height:18px;cursor:pointer}
	.wp-tl button+button{border-inline-start:1px solid var(--border-color)}
	.wp-tl button.on{background:var(--primary,#2F6FDE);color:#fff}
	textarea.wp-urdu{font-family:"Jameel Noori Nastaleeq","Noto Nastaliq Urdu","Noto Naskh Arabic",Tahoma,sans-serif!important;font-size:16px!important;line-height:1.9!important;text-align:right}
	.wp-val{display:inline-block;width:max-content;padding:2px 9px;border-radius:999px;font-size:12px;font-weight:600;background:var(--control-bg);color:var(--text-color)}
	.wp-val.ok{background:color-mix(in srgb,#2FA866 15%,var(--card-bg));color:#1E7D3A}
	.wp-val.warn{background:color-mix(in srgb,#F2B705 22%,var(--card-bg));color:#8A5A00}
	.wp-val.bad{background:color-mix(in srgb,#E03A3A 15%,var(--card-bg));color:#C0392B}
	.wp-has-pills select,.wp-has-pills .select-icon,.wp-has-pills .control-value{display:none!important}
	.wp-pills{display:flex;gap:6px;flex-wrap:wrap;margin-top:2px}
	.wp-pill{min-width:72px;padding:6px 14px;border-radius:9px;border:1.5px solid var(--border-color);background:var(--control-bg);
		color:var(--text-color);font-weight:600;font-size:13px;cursor:pointer}
	.wp-pill:hover:not(:disabled){border-color:var(--text-muted)}
	.wp-pill.on.good{background:#2FA866;border-color:#2FA866;color:#fff}
	.wp-pill.on.bad{background:#E03A3A;border-color:#E03A3A;color:#fff}
	.wp-pill.on.na{background:#6C7680;border-color:#6C7680;color:#fff}
	.wp-pills.ro .wp-pill:not(.on){display:none}
	.wp-pills.ro .wp-pill{cursor:default}
	.wp-sum{border:1px solid var(--border-color);border-radius:12px;padding:14px 16px;background:var(--card-bg)}
	.wp-sum-grid{display:grid;grid-template-columns:140px 1fr;gap:6px 14px;font-size:13px}
	.wp-sum-grid .k{color:var(--text-muted)}
	.wp-sum-h{margin-top:12px;font-size:13px}.wp-sum-h p{margin:3px 0 0;white-space:pre-wrap;unicode-bidi:plaintext}
	.wp-sum-h.warn b{color:#C0392B}
	.wp-sum-checks{margin-top:12px;display:grid;gap:4px}
	.wp-sum-checks .c{display:flex;justify-content:space-between;gap:12px;padding:6px 0;border-bottom:1px dashed var(--border-color);font-size:12.5px}
	.wp-ans{flex:none;font-weight:700;padding:1px 9px;border-radius:999px;font-size:12px}
	.wp-ans.good{color:#1E7D3A;background:color-mix(in srgb,#2FA866 14%,transparent)}
	.wp-ans.bad{color:#fff;background:#E03A3A}
	.wp-ans.na{color:var(--text-muted);background:var(--control-bg)}
	.wp-tl{display:grid;gap:12px;padding:4px 2px}
	.wp-tl-i{display:flex;gap:12px;align-items:flex-start;font-size:13px}
	.wp-tl-i .dot{width:12px;height:12px;border-radius:50%;background:var(--primary,#2F6FDE);margin-top:4px;flex:none}
	.wp-tl-gap{margin-inline-start:8px;font-size:11.5px;font-weight:600;color:var(--text-muted)}
	.wp-tl-total{margin-top:4px;padding-top:10px;border-top:1px solid var(--border-color);font-size:13px}
	.wp-exp{color:#E03A3A;margin-inline-end:6px}
	@media (max-width:640px){.wp-step .l{display:none}}
	.wp-decl{background:#FFF4D0;border:1.5px dashed #DDA800;border-radius:12px;padding:12px 14px}
	.wp-decl-tag{font-size:11px;font-weight:600;letter-spacing:.1em;text-transform:uppercase;background:#FFC21A;color:#2B2100;padding:2px 9px;border-radius:999px}
	.wp-decl p{margin:10px 0 0;color:#2B2100}
	.wp-stmt{margin:0;padding:10px 14px;border-radius:12px;background:var(--subtle-fg,#E2EBFB);font-weight:500}
	.wp-ur,.wp-chips[dir=rtl],.wp-type-ur{font-family:"Noto Nastaliq Urdu",var(--font-stack)}
	.wp-ur{line-height:1.9}
	.wp-ur *,.wp-chips[dir=rtl] *{letter-spacing:0!important;text-transform:none!important}
	.wp-ur .control-label,.wp-ur .section-head,.wp-ur .form-section-description,.wp-ur .help-box{line-height:1.9;text-align:right}
	.wp-type-ur{line-height:2!important}
	.wp-ur [data-fieldtype=Time] input,.wp-ur [data-fieldtype=Date] input,.wp-ur [data-fieldtype=Link] input{direction:ltr;text-align:right}
`;

const WP_EVENTS = {
	onload(frm) {
		if (!document.getElementById("wp-style")) {
			$("head").append(`<link id="wp-font" rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@400;600&display=swap"><style id="wp-style">${WP_STYLE}</style>`);
		}
	},
	refresh(frm) {
		const ur = wp_lang() === "ur";
		if (frm.is_new()) {
			if (frm.doc.permit_date && !frm.doc.reference_no) frm.set_value("reference_no", moment(frm.doc.permit_date).format("DD-MM-YYYY"));
			if (!frm.doc.valid_from_date) frm.set_value("valid_from_date", frappe.datetime.get_today());
			if (!frm.doc.valid_from) frm.set_value("valid_from", frappe.datetime.now_time());
			// Day always follows From (date), also when the date came from the default (today)
			if (frm.doc.valid_from_date && !frm.doc.valid_day) frm.trigger("valid_from_date");
			if (frm.doc.hse_register && !frm.doc.department) frm.trigger("hse_register");
			frm.set_intro(__("The Permit No is generated on save. Raise permits from the HSE Register using 'Create Work Permit' so the department and colour are filled in automatically."), "blue");
		}
		frm.add_custom_button(ur ? "English" : "اردو", () => {
			try { localStorage.setItem(WP_KEY, ur ? "en" : "ur"); } catch (e) { /* ignore */ }
			frm._wp_chk_lang = null;   // safety checks follow the new form language
			frm.refresh();
		});
		if (!frm.is_new()) {
			frm.add_custom_button(ur ? "پرنٹ" : "Print", () => {
				const open = () => window.open("/printview?doctype=" + encodeURIComponent(frm.doctype) +
					"&name=" + encodeURIComponent(frm.doc.name) +
					"&format=" + encodeURIComponent(ur ? "Work Permit Urdu" : "Work Permit") +
					"&no_letterhead=1&trigger_print=1", "_blank");
				frm.is_dirty() ? frm.save().then(open) : open();
			}).addClass("btn-primary");
		}
		wp_keyboard(frm);
		wp_apply(frm);
		$(frm.wrapper).find(".form-tabs-list .nav-link").off("click.wp").on("click.wp", () => wp_mark_active(frm));
	},
	before_workflow_action(frm) {
		const act = frm.selected_workflow_action;
		if (act === "Send Back") return wp_ask_reason(frm, __("Reason for sending back"));
		if (act === "Cancel Permit") return wp_ask_reason(frm, __("Reason for cancellation"));
		if (frm.is_dirty()) return frm.save();
	},
	after_workflow_action(frm) { frm.reload_doc(); },
	// selecting an HSE Register fills its production department and colour; Reference No = permit date
	hse_register(frm) {
		if (!frm.doc.hse_register) return;
		frappe.db.get_value("HSE Register", frm.doc.hse_register, ["department", "color"]).then((r) => {
			const v = (r && r.message) || {};
			if (v.department && !frm.doc.department) frm.set_value("department", v.department);
			if (v.color) frm.set_value("permit_color", v.color);  // permit colour always follows the register
		});
	},
	permit_date(frm) {
		if (frm.is_new() && frm.doc.permit_date) frm.set_value("reference_no", moment(frm.doc.permit_date).format("DD-MM-YYYY"));
	},
	valid_until_work_complete(frm) { wp_chips(frm); },
	// Day follows From (date); empty Until (date) defaults to the same date
	valid_from_date(frm) {
		const d = frm.doc.valid_from_date;
		if (!d) return;
		frm.set_value("valid_day", moment(d).format("dddd"));
		if (!frm.doc.valid_until_date || frm.doc.valid_until_date < d) frm.set_value("valid_until_date", d);
	},
	permit_color(frm) { wp_colors(frm); },
};
// refresh pills whenever a check changes
WP_CHECKS.forEach((f) => { WP_EVENTS[f] = (frm) => wp_check_pills(frm); });
frappe.ui.form.on("Work Permit", WP_EVENTS);
