// Work Order assignment popup
// - Assign hote hi assignee ki screen par popup (realtime)
// - Emergency / Urgent: jab tak "Acknowledge" ya "Start Work" na dabaye, har kuch minute baad dobara
// - Login / page reload par bhi pending alerts dobara aate hain
// - Kai tabs khule hon to popup sirf aik mein (server claim_show)
(function () {
	if (window.__wom_alerts_loaded) return;
	window.__wom_alerts_loaded = true;

	const API = "work_order_management.alerts.";
	const TICK_MS = 20 * 1000; // har 20 second check
	const SYNC_MS = 5 * 60 * 1000; // har 5 minute server se sync
	const alerts = {}; // name -> payload (+ local last_shown ms)
	const queue = [];
	let current = null;
	let title_timer = null;
	let original_title = null;

	const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
	const ms = (s) => (s ? moment(s).valueOf() : 0);
	const ago = (s) => (s ? moment(s).fromNow() : "");

	// ------------------------------------------------------------ boot
	function boot() {
		if (!frappe.session || !frappe.session.user || frappe.session.user === "Guest") return;
		if (window.__wom_alerts_booted) return;
		window.__wom_alerts_booted = true;
		inject_css();

		frappe.realtime.on("wom_assignment", (a) => {
			a._fresh = true;
			alerts[a.name] = a;
			enqueue(a.name, true);
		});
		frappe.realtime.on("wom_alert_closed", (d) => {
			delete alerts[d.name];
			remove_from_queue(d.name);
			if (current === d.name) hide();
		});

		sync();
		setInterval(tick, TICK_MS);
		setInterval(sync, SYNC_MS);
		document.addEventListener("visibilitychange", () => { if (!document.hidden) tick(); });
	}

	function sync() {
		frappe.xcall(API + "get_my_alerts").then((r) => {
			const live = new Set();
			(r.alerts || []).forEach((a) => {
				live.add(a.name);
				const old = alerts[a.name];
				alerts[a.name] = Object.assign(a, old ? { _local_shown: old._local_shown } : {});
			});
			Object.keys(alerts).forEach((n) => { if (!live.has(n)) { delete alerts[n]; remove_from_queue(n); if (current === n) hide(); } });
			tick();
		}).catch(() => {});
	}

	// kaun sa alert ab dikhana hai
	function due(a) {
		const last = Math.max(ms(a.last_shown), a._local_shown || 0);
		if (!last) return true; // kabhi nahi dikha
		if (!a.repeat_minutes) return false; // Normal: sirf aik dafa
		return Date.now() - last >= a.repeat_minutes * 60 * 1000 - 5000;
	}

	function tick() {
		Object.values(alerts).forEach((a) => { if (due(a)) enqueue(a.name, false); });
	}

	function enqueue(name, urgent_first) {
		if (current === name || queue.includes(name)) return;
		urgent_first ? queue.unshift(name) : queue.push(name);
		pump();
	}
	function remove_from_queue(name) {
		const i = queue.indexOf(name);
		if (i > -1) queue.splice(i, 1);
	}

	function pump() {
		if (current || !queue.length) return;
		const rank = { Emergency: 0, Urgent: 1 };
		queue.sort((x, y) => ((rank[(alerts[x] || {}).priority] ?? 2) - (rank[(alerts[y] || {}).priority] ?? 2)));
		const name = queue.shift();
		const a = alerts[name];
		if (!a) return pump();
		current = name;
		frappe.xcall(API + "claim_show", { name }).then((r) => {
			if (!r || !r.show || !alerts[name]) { current = null; return pump(); }
			a.times_shown = r.times_shown;
			a._local_shown = Date.now();
			show(a);
		}).catch(() => { current = null; });
	}

	// ------------------------------------------------------------ popup
	const COLOURS = { Red: "#E03A3A", Green: "#2FA866", Yellow: "#F2B705", Blue: "#2F6FDE" };
	const is_slip = (a) => !a.doctype || a.doctype === "Work Order Slip";

	function show(a) {
		hide(true);
		current = a.name;
		const p = a.priority || "Normal";
		const pending = Object.keys(alerts).length;
		const repeat = a.repeat_minutes;
		const reminder = a.times_shown > 1;
		const slip = is_slip(a);
		const heading = slip
			? (reminder ? __("Reminder: work order still waiting for you") : __("New work order assigned to you"))
			: (reminder ? __("Reminder") + ": " + (a.heading || "") : (a.heading || ""));
		const level = p === "Emergency" ? __("EMERGENCY") : p === "Urgent" ? __("URGENT") : "";
		const label = slip
			? (level || __("NEW ASSIGNMENT"))
			: [a.kind || "", a.colour ? __(a.colour).toUpperCase() : "", level].filter(Boolean).join(" · ");
		const icon = p === "Normal"
			? '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/></svg>'
			: '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>';

		const row = (k, v) => (v ? `<div class="wa-k">${esc(k)}</div><div class="wa-v">${v}</div>` : "");
		let id_html, desc_html, rows_html;
		if (slip) {
			id_html = `<a class="wa-open-link" href="#">${esc(a.slip)}</a>${a.machine ? `<span class="wa-machine">${esc(a.machine)}</span>` : ""}`;
			desc_html = a.fault ? `<div class="wa-fault">${esc(a.fault)}</div>` : "";
			rows_html =
				row(__("Department"), a.from_dept || a.to_dept ? `${esc(a.from_dept || "-")} <span class="wa-arrow">&rarr;</span> <b>${esc(a.to_dept || "-")}</b>` : "") +
				row(__("Requested by"), esc(a.requested_by)) +
				row(__("Assigned by"), a.assigned_by ? `${esc(a.assigned_by)} <span class="wa-muted">· ${esc(ago(a.assigned_on))}</span>` : "") +
				row(__("Fault reported"), a.fault_at ? `${esc(frappe.datetime.str_to_user(a.fault_at))} <span class="wa-muted">· ${esc(ago(a.fault_at))}</span>` : "") +
				row(__("Note"), esc(a.note));
		} else {
			const dot = a.colour && COLOURS[a.colour] ? `<span class="wa-dot" style="background:${COLOURS[a.colour]}"></span>` : "";
			id_html = `<a class="wa-open-link" href="#">${dot}${esc(a.id || a.docname)}</a>${a.subtitle ? `<span class="wa-machine">${esc(a.subtitle)}</span>` : ""}`;
			desc_html = a.note ? `<div class="wa-fault">${esc(a.note)}</div>` : "";
			rows_html = (a.rows || []).map((r) => row(r[0], esc(r[1]))).join("") +
				row(__("From"), a.assigned_by ? `${esc(a.assigned_by)} <span class="wa-muted">· ${esc(ago(a.assigned_on))}</span>` : "");
		}

		const html = `
		<div class="wa-overlay" role="dialog" aria-modal="true">
			<div class="wa-card wa-${esc(p)}">
				<div class="wa-band">
					<div class="wa-badge">${icon}<span>${esc(label)}</span></div>
					<div class="wa-band-r">
						${reminder ? `<span class="wa-chip">${__("Reminder #{0}", [a.times_shown - 1])}</span>` : ""}
						${pending > 1 ? `<span class="wa-chip">${__("{0} pending", [pending])}</span>` : ""}
					</div>
				</div>
				<div class="wa-body">
					<div class="wa-head">${esc(heading)}</div>
					<div class="wa-id">${id_html}</div>
					${desc_html}
					<div class="wa-grid">${rows_html}</div>
					${repeat ? `<div class="wa-repeat">${__("This alert will repeat every {0} minutes until you respond.", [repeat])}</div>` : ""}
				</div>
				<div class="wa-foot">
					${slip ? `<button class="wa-btn wa-ghost" data-act="open">${__("Open Work Order")}</button>` : "<span></span>"}
					<div class="wa-foot-r">
						${p === "Emergency" ? "" : `<button class="wa-btn wa-ghost" data-act="later">${repeat ? __("Remind me in {0} min", [repeat]) : __("Later")}</button>`}
						<button class="wa-btn wa-ghost" data-act="ack">${__("Acknowledge")}</button>
						${slip
							? `<button class="wa-btn wa-primary" data-act="start">${__("Start Work")}</button>`
							: `<button class="wa-btn wa-primary" data-act="open-ack">${esc(a.open_label || __("Open"))}</button>`}
					</div>
				</div>
			</div>
		</div>`;

		const el = $(html).appendTo(document.body);
		requestAnimationFrame(() => el.addClass("wa-in"));
		const route = () => frappe.set_route("Form", a.doctype || "Work Order Slip", a.docname || a.slip);

		el.find("[data-act=open], .wa-open-link").on("click", (e) => {
			e.preventDefault();
			// Emergency/Urgent: popup band, magar respond na kiya to phir aayega
			hide();
			route();
		});
		el.find("[data-act=later]").on("click", () => {
			if (!a.repeat_minutes) respond(a, "ack", true);
			else hide();
		});
		el.find("[data-act=ack]").on("click", () => respond(a, "ack"));
		el.find("[data-act=start]").on("click", () => respond(a, "start"));
		el.find("[data-act=open-ack]").on("click", () => respond(a, "ack", true).then(route));
		el.on("keydown", (e) => { if (e.key === "Escape" && p === "Normal") hide(); });

		play_sound(p);
		flash_title(p, slip ? a.slip : (a.id || a.docname));
		browser_notify(a, label);
	}

	function hide(silent) {
		$(".wa-overlay").remove();
		stop_title();
		if (!silent) {
			current = null;
			setTimeout(pump, 400);
		}
	}

	function respond(a, action, quiet) {
		const btns = $(".wa-overlay .wa-btn").prop("disabled", true);
		return frappe.xcall(API + "respond", { name: a.name, action }).then((r) => {
			delete alerts[a.name];
			hide();
			if (quiet) return;
			if (action === "start") {
				frappe.show_alert({ message: r && r.started ? __("{0}: work started", [a.slip]) : __("{0} acknowledged", [a.slip]), indicator: "green" });
				frappe.set_route("Form", "Work Order Slip", a.slip);
			} else {
				frappe.show_alert({ message: __("{0} acknowledged", [a.slip || a.id || a.docname]), indicator: "green" });
			}
		}).catch(() => btns.prop("disabled", false));
	}

	// ------------------------------------------------------------ attention helpers
	function play_sound(priority) {
		try {
			const Ctx = window.AudioContext || window.webkitAudioContext;
			if (!Ctx) return;
			const ctx = new Ctx();
			const beeps = priority === "Emergency" ? 3 : priority === "Urgent" ? 2 : 1;
			const freq = priority === "Normal" ? 660 : 880;
			for (let i = 0; i < beeps; i++) {
				const t = ctx.currentTime + i * 0.32;
				const o = ctx.createOscillator();
				const g = ctx.createGain();
				o.type = "sine";
				o.frequency.value = freq;
				g.gain.setValueAtTime(0.0001, t);
				g.gain.exponentialRampToValueAtTime(0.25, t + 0.02);
				g.gain.exponentialRampToValueAtTime(0.0001, t + 0.22);
				o.connect(g).connect(ctx.destination);
				o.start(t);
				o.stop(t + 0.25);
			}
			setTimeout(() => ctx.close && ctx.close(), 1500);
		} catch (e) { /* browser ne sound block kiya */ }
	}

	function flash_title(priority, slip) {
		stop_title();
		original_title = document.title;
		const msg = (priority === "Normal" ? "● " : "⚠ ") + __("Work order {0}", [slip]);
		let on = false;
		title_timer = setInterval(() => { document.title = (on = !on) ? msg : original_title; }, 1000);
	}
	function stop_title() {
		if (title_timer) clearInterval(title_timer);
		title_timer = null;
		if (original_title) document.title = original_title;
		original_title = null;
	}

	function browser_notify(a, label) {
		if (!("Notification" in window) || !document.hidden) return;
		const fire = () => {
			try {
				const n = new Notification(`${label}: ${a.slip || a.id || a.docname}`, {
					body: (is_slip(a) ? [a.machine, a.fault] : [a.heading, a.subtitle]).filter(Boolean).join(" — ").slice(0, 160),
					tag: "wom-" + a.name,
					requireInteraction: a.priority !== "Normal",
				});
				n.onclick = () => { window.focus(); n.close(); };
			} catch (e) { /* ignore */ }
		};
		if (Notification.permission === "granted") fire();
		else if (Notification.permission !== "denied") Notification.requestPermission().then((p) => p === "granted" && fire());
	}

	// ------------------------------------------------------------ styles
	function inject_css() {
		if (document.getElementById("wa-css")) return;
		const css = `
		.wa-overlay { position:fixed; inset:0; z-index:1060; display:flex; align-items:center; justify-content:center; padding:16px;
			background: rgba(15,23,42,.55); backdrop-filter: blur(2px); opacity:0; transition: opacity .18s ease; }
		.wa-overlay.wa-in { opacity:1; }
		.wa-card { width:100%; max-width:600px; border-radius:16px; overflow:hidden; background: var(--card-bg, #fff); color: var(--text-color, #1f272e);
			box-shadow: 0 24px 60px rgba(0,0,0,.35); transform: translateY(10px) scale(.98); transition: transform .2s ease; font-size:14px; }
		.wa-in .wa-card { transform:none; }
		.wa-band { display:flex; align-items:center; justify-content:space-between; gap:10px; padding:12px 20px; color:#fff; background:#2563eb; }
		.wa-Urgent .wa-band { background: linear-gradient(90deg, #ea580c, #f59e0b); }
		.wa-Emergency .wa-band { background: linear-gradient(90deg, #b91c1c, #ef4444); animation: wa-pulse 1.2s ease-in-out infinite; }
		.wa-Emergency { box-shadow: 0 0 0 3px rgba(239,68,68,.55), 0 24px 60px rgba(0,0,0,.35); }
		@keyframes wa-pulse { 0%,100% { filter: brightness(1); } 50% { filter: brightness(1.25); } }
		.wa-badge { display:flex; align-items:center; gap:8px; font-weight:800; letter-spacing:.12em; font-size:13px; }
		.wa-band-r { display:flex; gap:6px; }
		.wa-chip { font-size:11.5px; font-weight:600; padding:3px 9px; border-radius:999px; background: rgba(255,255,255,.22); white-space:nowrap; }
		.wa-body { padding:18px 22px 6px; }
		.wa-head { font-size:13px; color: var(--text-muted, #6b7280); font-weight:500; }
		.wa-id { display:flex; align-items:baseline; flex-wrap:wrap; gap:10px; margin-top:4px; }
		.wa-open-link { font-size:24px; font-weight:700; letter-spacing:-.01em; color: var(--text-color, #1f272e) !important; text-decoration:none; }
		.wa-open-link:hover { text-decoration:underline; }
		.wa-dot { display:inline-block; width:14px; height:14px; border-radius:50%; margin-right:8px; vertical-align:2px; }
		.wa-machine { font-size:15px; font-weight:600; color: var(--text-muted, #6b7280); }
		.wa-fault { margin-top:10px; padding:10px 12px; border-radius:10px; background: var(--subtle-fg, rgba(120,120,120,.08));
			border-left:3px solid #2563eb; white-space:pre-wrap; unicode-bidi:plaintext; max-height:120px; overflow:auto; }
		.wa-Urgent .wa-fault { border-left-color:#f59e0b; } .wa-Emergency .wa-fault { border-left-color:#ef4444; }
		.wa-grid { display:grid; grid-template-columns: 120px 1fr; gap:7px 12px; margin-top:14px; font-size:13.5px; }
		.wa-k { color: var(--text-muted, #6b7280); }
		.wa-v { min-width:0; overflow-wrap:anywhere; }
		.wa-arrow, .wa-muted { color: var(--text-muted, #6b7280); }
		.wa-repeat { margin-top:14px; font-size:12.5px; color:#b45309; display:flex; gap:6px; align-items:center; }
		.wa-Emergency .wa-repeat { color:#dc2626; }
		.wa-foot { display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap; padding:14px 22px 18px; }
		.wa-foot-r { display:flex; gap:8px; flex-wrap:wrap; }
		.wa-btn { font:inherit; font-size:13.5px; font-weight:600; padding:8px 14px; border-radius:9px; cursor:pointer; border:1px solid var(--border-color, #e5e7eb);
			background: transparent; color: var(--text-color, #1f272e); }
		.wa-btn:hover { background: var(--subtle-fg, rgba(120,120,120,.1)); }
		.wa-btn:disabled { opacity:.6; cursor:wait; }
		.wa-primary { background:#2563eb; border-color:#2563eb; color:#fff; }
		.wa-primary:hover { background:#1d4ed8; }
		.wa-Urgent .wa-primary { background:#ea580c; border-color:#ea580c; } .wa-Urgent .wa-primary:hover { background:#c2410c; }
		.wa-Emergency .wa-primary { background:#dc2626; border-color:#dc2626; } .wa-Emergency .wa-primary:hover { background:#b91c1c; }
		@media (max-width: 520px) { .wa-grid { grid-template-columns: 1fr; gap:2px; } .wa-k { margin-top:6px; } .wa-foot { flex-direction:column-reverse; align-items:stretch; } .wa-foot-r { flex-direction:column; } }
		`;
		const s = document.createElement("style");
		s.id = "wa-css";
		s.textContent = css;
		document.head.appendChild(s);
	}

	// desk ready hone par start (realtime tab tayyar hota hai)
	$(document).on("app_ready", boot);
	setTimeout(() => { if (window.frappe && frappe.app) boot(); }, 4000);
})();
