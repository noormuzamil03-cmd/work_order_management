// Work Order Slip — List view
//  * Status indicator per work status
//  * Apne department ke slips highlight:
//      - Pending (kaam baqi)          : rangeen patti (Normal neela, Urgent narangi, Emergency laal)
//      - Awaiting Approval (kaam ho chuka, approver ke paas) : grey, department ke khilaf nahi
//  * Upar banner + "My Department Pending" button
//  * Requesting department: "waiting for your confirmation" banner (kaam ho gaya, check kar ke confirm karein)

var WOS_LIST_COLORS = {
	"Not Started": "gray",
	"In Progress": "blue",
	"Pending Confirmation": "purple",
	"Pending Approval": "orange",
	"Rework Required": "red",
	"Completed": "green",
};
var WOS_PENDING_API = "work_order_management.dept_alerts.get_my_pending";
var wos_mine = { departments: [], labels: [], pending: {}, awaiting: {}, to_confirm: {} };

frappe.listview_settings["Work Order Slip"] = {
	add_fields: ["work_status", "priority", "assigned_department"],

	// Priority column: Emergency and Urgent both red (Emergency bold), Normal grey
	formatters: {
		priority(value) {
			if (!value) return "";
			const cls = value === "Emergency" || value === "Urgent" ? "red" : "gray";
			const bold = value === "Emergency" ? ' style="font-weight:700"' : "";
			return `<span class="indicator-pill ${cls} filterable ellipsis"${bold}><span class="ellipsis">${__(value)}</span></span>`;
		},
	},

	get_indicator(doc) {
		if (doc.docstatus === 0) return [__("Draft"), "red", "docstatus,=,0"];
		if (doc.docstatus === 2) return [__("Cancelled"), "red", "docstatus,=,2"];
		const label = doc.work_status === "Pending Approval" ? __("Awaiting Approval")
			: doc.work_status === "Pending Confirmation" ? __("Awaiting Confirmation") : __(doc.work_status);
		return [label, WOS_LIST_COLORS[doc.work_status] || "blue", "work_status,=," + doc.work_status];
	},

	onload(listview) {
		wos_add_list_css();
		listview.page.add_inner_button(__("My Department Pending"), () => wos_show_only_mine(listview));
	},

	refresh(listview) {
		wos_add_list_css();
		// department-wise counts of the current list (click = filter)
		// loaded once (frappe.require fetches again on every call)
		if (window.wom_dept_strip) window.wom_dept_strip(listview);
		else frappe.require("/assets/work_order_management/js/wom_dept_strip.js", () => window.wom_dept_strip(listview));
		// banners come at once from the last answer (no wait, nothing disappears while a filter is applied),
		// then the data is refreshed in the background (at most every 30 s, or when asked)
		if (wos_mine.loaded) wos_draw(listview);
		wos_load(listview);
	},
};

var wos_last_load = 0;
var wos_loading = null;

function wos_draw(listview) {
	wos_render_banner(listview);
	wos_render_confirm_banner(listview);
	// fixed order: confirmation banner first, then the department banner
	const host = listview.$frappe_list || listview.page.main;
	host.prepend(host.find(".wos-banner:not(.wos-confirm-banner)"));
	host.prepend(host.find(".wos-confirm-banner"));
	wos_highlight_rows(listview);
}

function wos_load(listview, force) {
	if (!force && wos_mine.loaded && Date.now() - wos_last_load < 30000) return Promise.resolve();
	if (wos_loading) return wos_loading.then(() => wos_draw(listview));
	wos_loading = frappe
		.xcall(WOS_PENDING_API)
		.then((r) => {
			const map = (list) => Object.fromEntries((list || []).map((p) => [p.name, p]));
			wos_mine = {
				loaded: true,
				departments: r.departments || [],
				labels: r.labels || [],
				pending: map(r.pending),
				awaiting: map(r.awaiting),
				to_confirm: Object.fromEntries((r.to_confirm || []).map((c) => [c.work_order_slip, c])),
				to_confirm_total: r.to_confirm_total || (r.to_confirm || []).length,
			};
			wos_last_load = Date.now();
			wos_draw(listview);
		})
		.catch(() => {})
		.finally(() => { wos_loading = null; });
	return wos_loading;
}

function wos_show_only_mine(listview) {
	if (!wos_mine.departments.length) {
		frappe.msgprint(__("Your user is not linked to an Employee with a department."));
		return;
	}
	listview.filter_area.clear(false).then(() =>
		listview.filter_area.add([
			["Work Order Slip", "docstatus", "=", 1],
			["Work Order Slip", "assigned_department", "in", wos_mine.departments],
			["Work Order Slip", "work_status", "not in", ["Completed", "Pending Approval", "Pending Confirmation"]],
		])
	);
}

function wos_render_banner(listview) {
	const host = listview.$frappe_list || listview.page.main;
	host.find(".wos-banner").remove();
	if (!wos_mine.departments.length) return;

	const rows = Object.values(wos_mine.pending);
	const n = rows.length;
	const waiting = Object.keys(wos_mine.awaiting).length;
	const emergency = rows.filter((p) => p.priority === "Emergency").length;
	const urgent = rows.filter((p) => p.priority === "Urgent").length;
	const normal = n - emergency - urgent;
	const dept = frappe.utils.escape_html(wos_mine.labels.join(", "));

	const chips = [
		emergency ? `<span class="indicator-pill red">${emergency} ${__("Emergency")}</span>` : "",
		urgent ? `<span class="indicator-pill orange">${urgent} ${__("Urgent")}</span>` : "",
		normal ? `<span class="indicator-pill blue">${normal} ${__("Normal")}</span>` : "",
		waiting ? `<span class="indicator-pill gray" title="${__("Work done, waiting for approver")}">${waiting} ${__("Awaiting Approval")}</span>` : "",
	].join("");

	const $b = $(`
		<div class="wos-banner ${n ? (emergency || urgent ? "urgent" : "") : "clear"}">
			<div class="wos-count">${n ? n : "&#10003;"}</div>
			<div class="wos-text">
				<div class="wos-title">${n
					? __("{0} work order(s) pending with {1}", [n, `<b>${dept}</b>`])
					: __("No pending work for {0}", [`<b>${dept}</b>`])}</div>
				<div class="wos-sub">${n
					? __("Highlighted rows are assigned to your department and the work is not done yet.")
					: __("All work assigned to your department is done.")}
					${waiting ? " " + __("{0} done and waiting for approval (not counted against your department).", [waiting]) : ""}</div>
			</div>
			<div class="wos-chips">${chips}</div>
			${n ? `<button class="btn btn-sm btn-primary wos-show">${__("Show only these")}</button>` : ""}
		</div>`);
	$b.find(".wos-show").on("click", () => wos_show_only_mine(listview));
	host.prepend($b);
}

function wos_render_confirm_banner(listview) {
	const host = listview.$frappe_list || listview.page.main;
	const rows = Object.values(wos_mine.to_confirm);
	const total = Math.max(wos_mine.to_confirm_total || 0, rows.length);
	const key = total + "|" + rows.slice(0, 6).map((c) => c.name + (c.waiting_hours || "")).join(",");
	const $have = host.find(".wos-confirm-banner");
	if ($have.length && $have.attr("data-key") === key) return;   // same as shown: leave it
	$have.remove();
	if (!rows.length) return;
	const esc = frappe.utils.escape_html;
	const dur = (h) => (h == null ? "" : h >= 24 ? __("{0} d", [Math.floor(h / 24)]) : __("{0} h", [h]));
	const short = (d) => (d || "").replace(/ - [^-]+$/, "");
	const oldest = rows[0];
	const $b = $(`
		<div class="wos-banner wos-confirm-banner" data-key="${esc(key)}">
			<div class="wos-count">${total}</div>
			<div class="wos-text">
				<div class="wos-title">${__("{0} work order(s) waiting for your confirmation", [total])}</div>
				<div class="wos-sub">${__("The work is done. Open each one, check it, then use Actions → Confirm Work Done or Not Satisfied.")}
					${oldest && oldest.waiting_hours != null ? " " + __("Oldest waiting {0}.", [dur(oldest.waiting_hours)]) : ""}</div>
				<div class="wos-confirm-list">${rows.slice(0, 6).map((c) => `
					<a href="#" data-c="${esc(c.name)}"><b>${esc(c.work_order_slip)}</b>
						<span>${esc(c.machine_name || "")}</span>
						<span class="text-muted">${esc(short(c.assigned_department))}${c.waiting_hours != null ? " · " + esc(dur(c.waiting_hours)) : ""}</span></a>`).join("")}
					${total > 6 ? `<span class="text-muted">${__("and {0} more", [total - 6])}</span>` : ""}
				</div>
			</div>
			<button class="btn btn-sm btn-primary wos-show-confirm">${__("Show only these")}</button>
		</div>`);
	$b.find("[data-c]").on("click", (e) => {
		e.preventDefault();
		frappe.set_route("Form", "Work Order Completion", $(e.currentTarget).attr("data-c"));
	});
	$b.find(".wos-show-confirm").on("click", () =>
		listview.filter_area.clear(false).then(() =>
			listview.filter_area.add(total > rows.length
				// more than the banner holds: every slip waiting for confirmation
				? [["Work Order Slip", "docstatus", "=", 1], ["Work Order Slip", "work_status", "=", "Pending Confirmation"]]
				: [["Work Order Slip", "name", "in", rows.map((c) => c.work_order_slip)]])
		)
	);
	host.prepend($b);
}

function wos_highlight_rows(listview) {
	listview.$result.find(".list-row-container").each((_, el) => {
		const $el = $(el);
		const name = $el.find("[data-name]").first().attr("data-name");
		const p = wos_mine.pending[name];
		const a = wos_mine.awaiting[name];
		const c = wos_mine.to_confirm[name];
		$el.removeClass("wos-pending wos-awaiting wos-confirm wos-p-Normal wos-p-Urgent wos-p-Emergency");
		$el.find(".wos-tag").remove();
		if (c) {
			$el.addClass("wos-confirm");
			$el.find(".list-subject").first().append(`<span class="wos-tag wos-tag-confirm"><span class="wos-dot"></span>${__("Your confirmation needed")}</span>`);
		} else if (p) {
			$el.addClass("wos-pending wos-p-" + (p.priority || "Normal"));
			const label = p.priority && p.priority !== "Normal"
				? __("{0} · Pending", [__(p.priority)])
				: __("Pending · your dept");
			$el.find(".list-subject").first().append(`<span class="wos-tag"><span class="wos-dot"></span>${label}</span>`);
		} else if (a) {
			$el.addClass("wos-awaiting");
			const since = a.waiting_hours != null ? " · " + __("{0} h", [a.waiting_hours]) : "";
			$el.find(".list-subject").first().append(`<span class="wos-tag wos-tag-wait">${__("Done · awaiting approval")}${since}</span>`);
		}
	});
}

function wos_add_list_css() {
	if (document.getElementById("wos-dept-css-v3")) return;
	$(`<style id="wos-dept-css-v3">
		.wos-banner { display:flex; align-items:center; gap:14px; margin:0 0 12px; padding:12px 16px;
			border:1px solid var(--border-color); border-left:4px solid var(--blue-500,#3b82f6);
			border-radius:10px; background:var(--card-bg,#fff); }
		.wos-banner.urgent { border-left-color:var(--red-500,#ef4444); }
		.wos-banner.clear { border-left-color:var(--green-500,#22c55e); }
		.wos-banner .wos-count { flex:none; min-width:46px; height:46px; padding:0 8px; border-radius:12px;
			display:flex; align-items:center; justify-content:center; font-size:20px; font-weight:700;
			background:var(--blue-50,#eff6ff); color:var(--blue-600,#2563eb); }
		.wos-banner.urgent .wos-count { background:var(--red-50,#fef2f2); color:var(--red-600,#dc2626); }
		.wos-banner.clear .wos-count { background:var(--green-50,#f0fdf4); color:var(--green-600,#16a34a); }
		.wos-banner .wos-text { flex:1; min-width:0; }
		.wos-banner .wos-title { font-weight:600; color:var(--text-color); }
		.wos-banner .wos-sub { font-size:12.5px; color:var(--text-muted); margin-top:2px; }
		.wos-banner .wos-chips { display:flex; gap:6px; flex-wrap:wrap; }
		.wos-confirm-banner { border-left-color:var(--purple-500,#8b5cf6); align-items:flex-start; }
		.wos-confirm-banner .wos-count { background:var(--purple-50,#f5f3ff); color:var(--purple-600,#7c3aed); }
		.wos-confirm-list { display:flex; flex-wrap:wrap; gap:6px 14px; margin-top:8px; font-size:12.5px; }
		.wos-confirm-list a { display:inline-flex; gap:6px; align-items:baseline; color:var(--text-color); }
		.wos-confirm-list a:hover b { text-decoration:underline; }
		.wos-confirm > .list-row { background:color-mix(in srgb, var(--purple-500,#8b5cf6) 8%, transparent);
			box-shadow: inset 4px 0 0 var(--purple-500,#8b5cf6); }
		.wos-tag.wos-tag-confirm { background:var(--purple-100,#ede9fe); color:var(--purple-700,#6d28d9); }

		.wos-pending > .list-row { background:color-mix(in srgb, var(--blue-500,#3b82f6) 7%, transparent);
			box-shadow: inset 4px 0 0 var(--blue-500,#3b82f6); }
		.wos-p-Urgent > .list-row { background:color-mix(in srgb, var(--orange-500,#f97316) 9%, transparent);
			box-shadow: inset 4px 0 0 var(--orange-500,#f97316); }
		.wos-p-Emergency > .list-row { background:color-mix(in srgb, var(--red-500,#ef4444) 10%, transparent);
			box-shadow: inset 4px 0 0 var(--red-500,#ef4444); }
		.wos-awaiting > .list-row { box-shadow: inset 4px 0 0 var(--gray-400,#9ca3af); }
		.wos-tag { display:inline-flex; align-items:center; gap:5px; margin-left:8px; padding:1px 8px;
			border-radius:999px; font-size:11px; font-weight:600; white-space:nowrap;
			background:var(--blue-100,#dbeafe); color:var(--blue-700,#1d4ed8); vertical-align:middle; }
		.wos-p-Urgent .wos-tag { background:var(--orange-100,#ffedd5); color:var(--orange-700,#c2410c); }
		.wos-p-Emergency .wos-tag { background:var(--red-100,#fee2e2); color:var(--red-700,#b91c1c); }
		.wos-tag.wos-tag-wait { background:var(--gray-100,#f3f4f6); color:var(--gray-700,#374151); }
		.wos-dot { width:7px; height:7px; border-radius:50%; background:currentColor; }
		.wos-p-Emergency .wos-dot { animation: wos-pulse 1.2s ease-in-out infinite; }
		@keyframes wos-pulse { 50% { opacity:.25; } }
		@media (prefers-reduced-motion: reduce) { .wos-p-Emergency .wos-dot { animation:none; } }
	</style>`).appendTo("head");
}
