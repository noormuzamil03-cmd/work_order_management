// Department strip for the Work Order Slip / Work Order Completion list views:
// every department of the current list with its count (current filters + the user's permissions).
// Click a department to filter the list to it, click it again to remove the filter.
// "Assigned" = department doing the work, "Requesting" = department that asked for it.
window.wom_dept_strip = function (listview, opts) {
	opts = opts || {};
	const doctype = listview.doctype;
	const fields = opts.fields || [["assigned_department", __("Assigned")], ["requesting_department", __("Requesting")]];
	const key = "wom_dept_strip_field:" + doctype;
	let field = localStorage.getItem(key) || fields[0][0];
	if (!fields.some((f) => f[0] === field)) field = fields[0][0];
	const esc = frappe.utils.escape_html;
	const short = (d) => (d || "").replace(/ - [^-]+$/, "");
	const COLORS = ["#e05d44", "#8b5cf6", "#d97706", "#059669", "#2563eb", "#db2777", "#0891b2", "#65a30d"];

	wom_dept_strip_css();
	const $old = listview.$frappe_list.find(".wom-dstrip");
	const $s = $old.length ? $old : $('<div class="wom-dstrip"></div>');
	if (!$old.length) listview.$result.before($s);

	const filters = listview.get_filters_for_args ? listview.get_filters_for_args() : [];
	// the department picked (a click here, or typed in the standard filter box: "=" or "like")
	const picked = filters.find((f) => f[1] === field && ["=", "like"].includes(f[2]));
	const active = picked ? String(picked[3] || "").replace(/^%|%$/g, "") : null;
	// only the newest answer is drawn (the list can refresh twice quickly)
	const token = ($s.data("token") || 0) + 1;
	$s.data("token", token);

	frappe.xcall("work_order_management.dept_alerts.department_counts", {
		doctype, field, filters: JSON.stringify(filters),
	}).then((rows) => {
		if ($s.data("token") !== token) return;
		rows = (rows || []).filter((r) => r.count);
		const total = rows.reduce((t, r) => t + r.count, 0);
		const toggle = fields.length > 1 ? `<span class="wom-dtoggle">${fields.map(([f, l]) =>
			`<button data-f="${f}" class="${f === field ? "on" : ""}">${esc(l)}</button>`).join("")}</span>` : "";
		$s.html(`
			<div class="wom-dhead">${toggle}
				<span class="wom-dtotal">${esc(__("{0} departments · {1} records", [rows.length, total]))}</span>
				${active ? `<button class="wom-dclear">${esc(__("Show all departments"))}</button>` : ""}</div>
			<div class="wom-dlist">${rows.map((r, i) => `
				<button class="wom-dchip${active && (r.name === active || r.name.toLowerCase() === active.toLowerCase()) ? " on" : ""}" data-d="${esc(r.name)}" title="${esc(r.name || __("Not set"))}">
					<i style="background:${COLORS[i % COLORS.length]}"></i>${esc(short(r.name) || __("Not set"))}<b>${r.count}</b>
				</button>`).join("") || `<span class="text-muted">${esc(__("No records"))}</span>`}</div>`);
		$s.find("[data-f]").on("click", (e) => {
			const f = $(e.currentTarget).attr("data-f");
			if (f === field) return;
			localStorage.setItem(key, f);
			const other = fields.map((x) => x[0]).filter((x) => x !== f);
			// switching side: drop a department filter of the other side, then redraw
			Promise.all(other.map((o) => listview.filter_area.remove(o))).then(() => window.wom_dept_strip(listview, opts));
		});
		$s.find("[data-d]").on("click", (e) => {
			const d = $(e.currentTarget).attr("data-d");
			listview.filter_area.remove(field).then(() => {
				if (d && d !== active) listview.filter_area.add([[doctype, field, "=", d]]);
			});
		});
		$s.find(".wom-dclear").on("click", () => listview.filter_area.remove(field));
	}).catch(() => $s.empty());
};

function wom_dept_strip_css() {
	if (document.getElementById("wom-dstrip-css")) return;
	$(`<style id="wom-dstrip-css">
		.wom-dstrip { margin:0 0 10px; padding:10px 12px; border:1px solid var(--border-color); border-radius:10px;
			background:var(--card-bg,#fff); }
		.wom-dstrip:empty { display:none; }
		.wom-dhead { display:flex; align-items:center; gap:10px; margin-bottom:8px; font-size:12px; color:var(--text-muted); }
		.wom-dtoggle { display:inline-flex; border:1px solid var(--border-color); border-radius:8px; overflow:hidden; }
		.wom-dtoggle button { border:0; background:none; padding:3px 10px; font-size:12px; color:var(--text-muted); }
		.wom-dtoggle button.on { background:var(--control-bg,#f3f3f3); color:var(--text-color); font-weight:600; }
		.wom-dclear { margin-left:auto; border:0; background:none; color:var(--blue-500,#2563eb); font-size:12px; }
		.wom-dlist { display:flex; flex-wrap:wrap; gap:4px 14px; max-height:118px; overflow:auto; }
		.wom-dchip { display:inline-flex; align-items:center; gap:6px; border:0; background:none; padding:2px 4px;
			border-radius:6px; font-size:12.5px; color:var(--text-color); white-space:nowrap; }
		.wom-dchip i { width:8px; height:8px; border-radius:2px; display:inline-block; }
		.wom-dchip b { font-weight:500; color:var(--text-muted); }
		.wom-dchip:hover { background:var(--control-bg,#f3f3f3); }
		.wom-dchip.on { background:var(--blue-50,#eff6ff); box-shadow:inset 0 0 0 1px var(--blue-400,#60a5fa); }
	</style>`).appendTo("head");
}
