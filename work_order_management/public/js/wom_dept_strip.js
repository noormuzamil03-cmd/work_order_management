// Department strip for the Work Order Slip / Work Order Completion list views.
//  * every department of the current list with its count (current filters + the user's permissions)
//  * a small bar per department split by status, urgent / emergency count, full breakdown on hover
//  * click = filter the list to that department (and its sub-departments, like the filter box does),
//    click again = remove; "Assigned" = department doing the work, "Requesting" = department that asked
//  * search box when there are many departments
window.wom_dept_strip = function (listview, opts) {
	opts = opts || {};
	const doctype = listview.doctype;
	const fields = opts.fields || [["assigned_department", __("Assigned")], ["requesting_department", __("Requesting")]];
	const key = "wom_dept_strip_field:" + doctype;
	let field = localStorage.getItem(key) || fields[0][0];
	if (!fields.some((f) => f[0] === field)) field = fields[0][0];
	const esc = frappe.utils.escape_html;
	const short = (d) => (d || "").replace(/ - [^-]+$/, "");
	const DOTS = ["#e05d44", "#8b5cf6", "#d97706", "#059669", "#2563eb", "#db2777", "#0891b2", "#65a30d"];
	const STATUS = [ // order + colour of the bar parts
		["Not Started", "#9ca3af"], ["In Progress", "#3b82f6"], ["Rework Required", "#ef4444"],
		["Pending Confirmation", "#8b5cf6"], ["Pending Approval", "#f59e0b"], ["Approved", "#22c55e"],
		["Completed", "#22c55e"], ["Pending", "#9ca3af"], ["Not set", "#d1d5db"],
	];
	const LABEL = { "Pending Confirmation": __("Awaiting Confirmation"), "Pending Approval": __("Awaiting Approval") };
	const colour = (s) => (STATUS.find((x) => x[0] === s) || [s, "#cbd5e1"])[1];
	const order = (s) => { const i = STATUS.findIndex((x) => x[0] === s); return i < 0 ? 99 : i; };
	const TREE_OPS = ["descendants of (inclusive)", "descendants of"];

	wom_dept_strip_css();
	const $old = listview.$frappe_list.find(".wom-dstrip");
	const $s = $old.length ? $old : $('<div class="wom-dstrip"></div>');
	if (!$old.length) listview.$result.before($s);

	const filters = listview.get_filters_for_args ? listview.get_filters_for_args() : [];
	// the department picked here or in the filter box ("=", "like" or the tree filter "descendants of")
	const picked = filters.find((f) => f[1] === field && ["=", "like", ...TREE_OPS].includes(f[2]));
	const active = picked ? String(picked[3] || "").replace(/^%|%$/g, "") : null;
	const tree = picked && TREE_OPS.includes(picked[2]);
	const token = ($s.data("token") || 0) + 1;
	$s.data("token", token);
	const search = ($s.data("search") || "").toLowerCase();

	frappe.xcall("work_order_management.dept_alerts.department_counts", {
		doctype, field, filters: JSON.stringify(filters),
	}).then((rows) => {
		if ($s.data("token") !== token) return;
		rows = (rows || []).filter((r) => r.count);
		const total = rows.reduce((t, r) => t + r.count, 0);
		// a department with sub-departments in this list shows its own + theirs: the same number the list
		// shows when it is clicked (the filter includes sub-departments)
		rows.forEach((r) => {
			r.subs = rows.filter((x) => (x.ancestors || []).includes(r.name));
			r.all = r.count + r.subs.reduce((t, x) => t + x.count, 0);
			r.all_urgent = (r.urgent || 0) + r.subs.reduce((t, x) => t + (x.urgent || 0), 0);
		});
		const is_on = (r) => active && (r.name === active || (r.name || "").toLowerCase() === active.toLowerCase());
		const is_sub = (r) => tree && active && (r.ancestors || []).includes(active);
		const on_row = rows.find(is_on);
		const picked_n = on_row ? (tree ? on_row.all : on_row.count) : 0;
		const subs = rows.filter(is_sub);
		const statuses = [...new Set(rows.flatMap((r) => Object.keys(r.parts || {})))].sort((a, b) => order(a) - order(b));

		const bar = (r) => {
			const parts = Object.entries(r.parts || {}).sort((a, b) => order(a[0]) - order(b[0]));
			return parts.length ? `<span class="wom-dbar">${parts.map(([s, n]) =>
				`<span style="flex:${n};background:${colour(s)}"></span>`).join("")}</span>` : "";
		};
		const tip = (r) => [r.name || __("Not set"),
			r.subs.length ? `${r.all} ${__("records")} = ${r.count} ${__("own")} + ${r.subs.map((x) => `${x.count} ${short(x.name)}`).join(" + ")} (${__("sub-department")})`
				: `${r.count} ${__("records")}`]
			.concat(rows.filter((x) => (r.ancestors || []).includes(x.name)).map((x) =>
				__("Sub-department of {0} (also counted there)", [short(x.name)])))
			.concat(Object.entries(r.parts || {}).sort((a, b) => order(a[0]) - order(b[0]))
				.map(([s, n]) => `${__(LABEL[s] || s)}: ${n}`))
			.concat(r.all_urgent ? [`${__("Urgent / Emergency")}: ${r.all_urgent}`] : []).join("\n");
		const toggle = fields.length > 1 ? `<span class="wom-dtoggle">${fields.map(([f, l]) =>
			`<button data-f="${f}" class="${f === field ? "on" : ""}">${esc(l)}</button>`).join("")}</span>` : "";
		const has_urgent = rows.some((r) => r.urgent);
		const legend = statuses.length > 1 || has_urgent ? `<span class="wom-dlegend">${statuses.length > 1 ? statuses.map((s) =>
			`<span><i style="background:${colour(s)}"></i>${esc(__(LABEL[s] || s))}</span>`).join("") : ""}${has_urgent
			? `<span><em class="wom-dl-u">n ${esc(__("urgent"))}</em>${esc(__("Urgent + Emergency"))}</span>` : ""}</span>` : "";
		const info = active
			? `<span class="wom-dpicked">${esc(short(active))}${tree && subs.length ? " " + esc(__("(with {0})", [subs.map((x) => short(x.name)).join(", ")])) : ""}: <b>${picked_n}</b></span>`
			: `<span class="wom-dtotal">${esc(__("{0} departments · {1} records", [rows.length, total]))}</span>`;

		$s.html(`
			<div class="wom-dhead">${toggle}${info}${legend}
				<span class="wom-dright">
					${rows.length > 15 ? `<input class="wom-dsearch" placeholder="${esc(__("Search department"))}" value="${esc(search)}">` : ""}
					${active ? `<button class="wom-dclear">${esc(__("Show all departments"))}</button>` : ""}
				</span></div>
			<div class="wom-dlist">${rows.map((r, i) => `
				<button class="wom-dchip${is_on(r) ? " on" : is_sub(r) ? " sub" : ""}" data-d="${esc(r.name)}"
					data-s="${esc((r.name || "").toLowerCase())}" title="${esc(tip(r))}">
					<span class="wom-dtop"><i style="background:${DOTS[i % DOTS.length]}"></i>${esc(short(r.name) || __("Not set"))}<b>${r.all}</b>${r.all_urgent ? `<em title="${esc(__("Urgent / Emergency"))}">${r.all_urgent} ${esc(__("urgent"))}</em>` : ""}</span>
					${bar(r)}
				</button>`).join("") || `<span class="text-muted">${esc(__("No records"))}</span>`}</div>`);

		const filter_chips = (q) => $s.find("[data-s]").each((_, el) => $(el).toggle(!q || el.dataset.s.includes(q)));
		filter_chips(search);
		$s.find(".wom-dsearch").on("input", (e) => { $s.data("search", e.target.value); filter_chips(e.target.value.toLowerCase()); });
		$s.find("[data-f]").on("click", (e) => {
			const f = $(e.currentTarget).attr("data-f");
			if (f === field) return;
			localStorage.setItem(key, f);
			const other = fields.map((x) => x[0]).filter((x) => x !== f);
			Promise.all(other.map((o) => listview.filter_area.remove(o))).then(() => window.wom_dept_strip(listview, opts));
		});
		$s.find("[data-d]").on("click", (e) => {
			const d = $(e.currentTarget).attr("data-d");
			listview.filter_area.remove(field).then(() => {
				// same as the filter box: the department with its sub-departments
				if (d && d !== active) listview.filter_area.add([[doctype, field, "descendants of (inclusive)", d]]);
			});
		});
		$s.find(".wom-dclear").on("click", () => listview.filter_area.remove(field));
	}).catch(() => $s.empty());
};

function wom_dept_strip_css() {
	if (document.getElementById("wom-dstrip-css-v3")) return;
	$("#wom-dstrip-css, #wom-dstrip-css-v2").remove();
	$(`<style id="wom-dstrip-css-v3">
		.wom-dstrip { margin:0 0 10px; padding:10px 12px; border:1px solid var(--border-color); border-radius:10px;
			background:var(--card-bg,#fff); }
		.wom-dstrip:empty { display:none; }
		.wom-dhead { display:flex; align-items:center; flex-wrap:wrap; gap:8px 14px; margin-bottom:8px; font-size:12px; color:var(--text-muted); }
		.wom-dtoggle { display:inline-flex; border:1px solid var(--border-color); border-radius:8px; overflow:hidden; }
		.wom-dtoggle button { border:0; background:none; padding:3px 10px; font-size:12px; color:var(--text-muted); }
		.wom-dtoggle button.on { background:var(--control-bg,#f3f3f3); color:var(--text-color); font-weight:600; }
		.wom-dpicked { color:var(--text-color); }
		.wom-dlegend { display:inline-flex; flex-wrap:wrap; gap:4px 10px; }
		.wom-dlegend span { display:inline-flex; align-items:center; gap:4px; }
		.wom-dlegend i { width:10px; height:4px; border-radius:2px; display:inline-block; }
		.wom-dright { margin-left:auto; display:inline-flex; align-items:center; gap:10px; }
		.wom-dsearch { height:24px; width:170px; padding:0 8px; border:1px solid var(--border-color); border-radius:6px;
			font-size:12px; background:var(--control-bg,#f3f3f3); color:var(--text-color); }
		.wom-dclear { border:0; background:none; color:var(--blue-500,#2563eb); font-size:12px; }
		.wom-dlist { display:flex; flex-wrap:wrap; gap:6px 8px; max-height:132px; overflow:auto; }
		.wom-dchip { display:inline-flex; flex-direction:column; gap:3px; border:1px solid transparent; background:none;
			padding:3px 6px; border-radius:6px; font-size:12.5px; color:var(--text-color); white-space:nowrap; text-align:left; }
		.wom-dtop { display:inline-flex; align-items:center; gap:6px; }
		.wom-dchip i { width:8px; height:8px; border-radius:2px; display:inline-block; }
		.wom-dchip b { font-weight:500; color:var(--text-muted); }
		.wom-dchip em { font-style:normal; font-size:11px; font-weight:600; color:#fff; background:var(--red-500,#ef4444);
			border-radius:8px; padding:0 5px; line-height:15px; }
		.wom-dl-u { font-style:normal; font-size:10.5px; font-weight:600; color:#fff; background:var(--red-500,#ef4444);
			border-radius:8px; padding:0 5px; line-height:14px; margin-right:2px; }
		.wom-dbar { display:flex; height:3px; border-radius:2px; overflow:hidden; gap:1px; }
		.wom-dchip:hover { background:var(--control-bg,#f3f3f3); }
		.wom-dchip.on { background:var(--blue-50,#eff6ff); border-color:var(--blue-400,#60a5fa); }
		.wom-dchip.sub { background:var(--blue-50,#eff6ff); border-style:dashed; border-color:var(--blue-300,#93c5fd); }
	</style>`).appendTo("head");
}
