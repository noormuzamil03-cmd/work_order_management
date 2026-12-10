# Copyright (c) 2026, ATS Synthetic (Pvt) Ltd
# HTML / CSS / JS of the "Attendance Check Dashboard" custom block (see attendance_check_dashboard.build).
#
# Design: the day's attendance register. Every square is one person's attendance record,
# grouped by department: maroon when HR has checked it, hollow when it is still to check.
# Numbers, people, hours and days around it all open the records behind them.

BLOCK_HTML = """
<div class="acd" tabindex="-1">
  <header class="acd-top">
    <div class="acd-titles">
      <h2>Attendance check</h2>
      <p><span data-k="day"></span><span class="acd-live" title="Refreshes by itself when anyone saves checks in the Attendance Checking Tool"><i></i>Live</span></p>
    </div>
    <nav class="acd-nav" aria-label="Day and department">
      <button class="acd-b ico" data-act="prev" title="Previous day (←)" aria-label="Previous day">&#8249;</button>
      <input class="acd-i" type="date" data-f="date" aria-label="Day">
      <button class="acd-b ico" data-act="next" title="Next day (→)" aria-label="Next day">&#8250;</button>
      <button class="acd-b" data-act="latest" title="Latest day with attendance">Latest</button>
      <select class="acd-i acd-dept" data-f="department" aria-label="Department"><option value="">All departments</option></select>
      <button class="acd-b ico" data-act="refresh" title="Refresh" aria-label="Refresh">&#8635;</button>
      <button class="acd-b main" data-act="tool">Open checking tool</button>
    </nav>
  </header>

  <section class="acd-hero">
    <div class="acd-state">
      <p class="acd-big"><a data-go="checked" data-k="checked">–</a> <span>of</span> <a data-go="total" data-k="total">–</a> <span>records checked</span></p>
      <div class="acd-track" data-go="unchecked" title="Show the records still to check"><i data-k="bar"></i></div>
      <dl class="acd-facts">
        <div data-go="unchecked"><dt>Still to check</dt><dd data-k="unchecked">–</dd></div>
        <div data-go="who"><dt>People checking</dt><dd data-k="people">–</dd></div>
        <div data-go="recent"><dt>Last check</dt><dd data-k="last">–</dd></div>
        <div><dt>Done</dt><dd data-k="pct">–</dd></div>
      </dl>
    </div>
    <div class="acd-tools">
      <input class="acd-i acd-find" type="search" data-f="find" placeholder="Find a person or ID" aria-label="Find a person">
      <div class="acd-chips" data-k="chips" role="group" aria-label="Highlight by status"></div>
      <div class="acd-key"><span><i class="k"></i>Checked</span><span><i class="u"></i>Not checked</span></div>
    </div>
  </section>

  <section class="acd-reg" aria-label="Attendance register">
    <div data-k="register"></div>
  </section>

  <div class="acd-two">
    <section class="acd-panel" data-sec="who">
      <h3>Who checked</h3>
      <div data-k="who"></div>
    </section>
    <section class="acd-panel">
      <h3>When the checking was done</h3>
      <div data-k="hours"></div>
    </section>
  </div>

  <div class="acd-two">
    <section class="acd-panel">
      <h3>Last seven days</h3>
      <div data-k="trend"></div>
    </section>
    <section class="acd-panel">
      <h3>By attendance status</h3>
      <div data-k="status"></div>
    </section>
  </div>

  <section class="acd-panel" data-sec="recent">
    <h3>Latest checks</h3>
    <div data-k="recent"></div>
  </section>
</div>
"""

BLOCK_CSS = """
:host { display:block; }
.acd {
  --m:#7b1e2b; --m2:#9c2a3a; --m-soft:rgba(123,30,43,.09); --m-txt:#7b1e2b;
  --ink:var(--text-color, #1f2328); --slate:var(--text-muted, #667085);
  --line:var(--border-color, #e3e6ea); --paper:var(--card-bg, #fff); --hover:var(--subtle-fg, rgba(0,0,0,.04));
  --hollow:var(--border-color, #d6dae0);
  color:var(--ink); font-family:var(--font-stack, Inter, system-ui, sans-serif);
  font-variant-numeric:tabular-nums; padding:6px 2px 10px; outline:none;
}
:host-context([data-theme="dark"]) .acd { --m-txt:#e8828f; --m-soft:rgba(232,130,143,.14); }
.acd * { box-sizing:border-box; }
.acd a { color:inherit; text-decoration:none; cursor:pointer; }
.acd h2, .acd h3, .acd p { margin:0; }

/* header */
.acd-top { display:flex; justify-content:space-between; align-items:flex-end; gap:18px; flex-wrap:wrap; padding-bottom:16px; border-bottom:2px solid var(--m); }
.acd-titles h2 { font-size:26px; font-weight:750; letter-spacing:-.4px; line-height:1.15; }
.acd-titles p { color:var(--slate); font-size:14px; margin-top:4px; display:flex; gap:12px; align-items:center; }
.acd-live { display:inline-flex; align-items:center; gap:6px; font-size:12px; font-weight:600; color:var(--m-txt); }
.acd-live i { width:7px; height:7px; border-radius:50%; background:var(--m); box-shadow:0 0 0 0 rgba(123,30,43,.5); animation:acd-pulse 2.4s infinite; }
@keyframes acd-pulse { 70% { box-shadow:0 0 0 7px rgba(123,30,43,0); } 100% { box-shadow:0 0 0 0 rgba(123,30,43,0); } }
.acd-nav { display:flex; gap:6px; align-items:center; flex-wrap:wrap; }
.acd-i, .acd-b { height:34px; border:1px solid var(--line); background:var(--paper); color:var(--ink); border-radius:6px; padding:0 11px; font:inherit; font-size:13.5px; }
.acd-b { cursor:pointer; font-weight:550; }
.acd-b:hover { background:var(--hover); }
.acd-b.ico { width:34px; padding:0; font-size:19px; line-height:1; }
.acd-b.main { background:var(--m); border-color:var(--m); color:#fff; }
.acd-b.main:hover { background:var(--m2); }
.acd-dept { max-width:230px; }
.acd :focus-visible { outline:2px solid var(--m); outline-offset:2px; }

/* hero: the state of the day */
.acd-hero { display:grid; grid-template-columns:minmax(0,1.5fr) minmax(260px,1fr); gap:28px; align-items:end; padding:22px 0 18px; }
.acd-big { font-size:20px; color:var(--slate); line-height:1.25; }
.acd-big a { font-size:54px; font-weight:780; letter-spacing:-1.5px; color:var(--ink); }
.acd-big a[data-go="checked"] { color:var(--m-txt); }
.acd-big a:hover { text-decoration:underline; text-decoration-thickness:3px; text-underline-offset:6px; }
.acd-track { height:14px; margin:14px 0 16px; background:var(--m-soft); border-radius:3px; overflow:hidden; cursor:pointer; }
.acd-track i { display:block; height:100%; width:0; background:var(--m); transition:width .7s cubic-bezier(.2,.7,.2,1); }
.acd-facts { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); margin:0; border-top:1px solid var(--line); }
.acd-facts div { padding:10px 12px 2px 0; }
.acd-facts div[data-go] { cursor:pointer; }
.acd-facts div[data-go]:hover dd { color:var(--m-txt); }
.acd-facts dt { font-size:12.5px; color:var(--slate); }
.acd-facts dd { margin:2px 0 0; font-size:21px; font-weight:700; }
.acd-tools { display:flex; flex-direction:column; gap:10px; }
.acd-find { width:100%; }
.acd-chips { display:flex; flex-wrap:wrap; gap:6px; }
.acd-chip { border:1px solid var(--line); background:var(--paper); color:var(--ink); border-radius:20px; padding:4px 11px; font:inherit; font-size:12.5px; cursor:pointer; }
.acd-chip b { font-weight:700; margin-left:4px; }
.acd-chip[aria-pressed="true"] { background:var(--ink); color:var(--paper); border-color:var(--ink); }
.acd-key { display:flex; gap:16px; font-size:12.5px; color:var(--slate); }
.acd-key i { display:inline-block; width:11px; height:11px; border-radius:2px; margin-right:6px; vertical-align:-1px; }
.acd-key i.k { background:var(--m); } .acd-key i.u { border:1.5px solid var(--hollow); }

/* the register */
.acd-reg { border-top:1px solid var(--line); padding-top:6px; margin-bottom:22px; }
.acd-dep { display:grid; grid-template-columns:200px 92px minmax(0,1fr); gap:14px; align-items:start; padding:9px 0; border-bottom:1px solid var(--line); }
.acd-dep-name { font-size:13.5px; font-weight:650; cursor:pointer; line-height:1.3; }
.acd-dep-name:hover { color:var(--m-txt); }
.acd-dep-name small { display:block; font-weight:400; color:var(--slate); font-size:12px; }
.acd-dep-n { font-size:12.5px; color:var(--slate); text-align:right; line-height:1.3; }
.acd-dep-n b { display:block; font-size:15px; color:var(--ink); }
.acd-dep-n.done b { color:var(--m-txt); }
.acd-sq { display:flex; flex-wrap:wrap; gap:3px; padding-top:3px; }
.acd-sq i { width:11px; height:11px; border-radius:2px; border:1.5px solid var(--hollow); cursor:pointer; transition:transform .12s; }
.acd-sq i.k { background:var(--m); border-color:var(--m); }
.acd-sq i:hover { transform:scale(1.6); position:relative; z-index:2; }
.acd-reg.filtering .acd-sq i:not(.hit) { opacity:.13; }
.acd-reg.filtering .acd-sq i.hit { outline:2px solid var(--ink); outline-offset:1px; }
.acd-reg.filtering .acd-dep.none { display:none; }
.acd-more { margin-top:10px; }

/* panels */
.acd-two { display:grid; grid-template-columns:1fr 1fr; gap:28px; margin-bottom:22px; }
.acd-panel { border-top:1px solid var(--line); padding-top:12px; min-width:0; }
.acd-panel h3 { font-size:15px; font-weight:700; margin-bottom:10px; }
.acd-row { display:grid; gap:12px; align-items:center; padding:9px 4px; border-bottom:1px dashed var(--line); cursor:pointer; font-size:13.5px; }
.acd-row:hover { background:var(--hover); }
.acd-row:last-child { border-bottom:0; }
.acd-who { grid-template-columns:34px minmax(0,1fr) 64px 120px; }
.acd-rec { grid-template-columns:minmax(0,1.2fr) minmax(0,1fr) 140px; }
.acd-av { width:34px; height:34px; border-radius:50%; background:var(--m-soft); color:var(--m-txt); display:flex; align-items:center; justify-content:center; font-weight:700; font-size:12.5px; }
.acd-nm b { display:block; font-weight:620; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.acd-nm small, .acd-mut { color:var(--slate); font-size:12px; }
.acd-share { height:4px; background:var(--m-soft); border-radius:2px; overflow:hidden; margin-top:5px; }
.acd-share i { display:block; height:100%; background:var(--m); }
.acd-num { text-align:right; font-weight:750; font-size:16px; }
.acd-empty { color:var(--slate); font-size:13.5px; padding:18px 2px; }

.acd-svg { width:100%; display:block; }
.acd-svg .col { cursor:pointer; }
.acd-svg .col:hover .t, .acd-svg .col:hover .h { opacity:.75; }
.acd-svg .t { fill:var(--hollow); } .acd-svg .c, .acd-svg .h { fill:var(--m); }
.acd-svg .on { fill:none; stroke:var(--ink); stroke-width:1.5; }
.acd-svg text { fill:var(--slate); font-size:10.5px; text-anchor:middle; font-family:inherit; }
.acd-svg text.v { fill:var(--ink); font-weight:650; }
.acd-svg line { stroke:var(--line); }

.acd-st { display:grid; grid-template-columns:minmax(0,1fr) 120px 110px; gap:12px; align-items:center; padding:9px 4px; border-bottom:1px dashed var(--line); cursor:pointer; font-size:13.5px; }
.acd-st:hover { background:var(--hover); }
.acd-st:last-child { border-bottom:0; }
.acd-mini { height:7px; background:var(--m-soft); border-radius:2px; overflow:hidden; }
.acd-mini i { display:block; height:100%; background:var(--m); }

.acd.loading [data-k] { opacity:.5; transition:opacity .2s; }
@media (max-width: 1100px) { .acd-hero, .acd-two { grid-template-columns:1fr; } .acd-dep { grid-template-columns:160px 80px minmax(0,1fr); } }
@media (max-width: 640px) { .acd-facts { grid-template-columns:repeat(2, minmax(0,1fr)); } .acd-dep { grid-template-columns:1fr auto; } .acd-sq { grid-column:1 / -1; } .acd-big a { font-size:40px; } }
@media (prefers-reduced-motion: reduce) { .acd * { animation:none !important; transition:none !important; } }
"""

BLOCK_JS = r"""
const el = root_element;
const API = "work_order_management.attendance_check_dashboard.";
const q = (s) => el.querySelector(s);
const qa = (s) => el.querySelectorAll(s);
const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
const num = (v) => (Number(v) || 0).toLocaleString("en-PK");
const pct = (a, b) => (b ? Math.round((a / b) * 1000) / 10 : 0);
const put = (k, html) => { const n = el.querySelector('[data-k="' + k + '"]'); if (n) n.innerHTML = html; };
const initials = (n) => (n || "?").split(" ").filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();
const clock = (d) => (d ? moment(d).format("h:mm a") : "–");
const dept_name = (d) => (d || "No department").replace(/ - [^-]+$/, "");
const SQUARE_LIMIT = 120;   // squares shown per department before "show all"

const state = { date: null, department: "", data: null, status: "", find: "", open: {} };
const root = q(".acd");

// ---------- controls
const date_in = q('[data-f="date"]'), dept_in = q('[data-f="department"]'), find_in = q('[data-f="find"]');
frappe.xcall(API + "get_departments").then((list) => {
  dept_in.innerHTML = '<option value="">' + __("All departments") + "</option>" +
    (list || []).map((d) => `<option value="${esc(d)}">${esc(d)}</option>`).join("");
  dept_in.value = state.department;
}).catch(() => {});
date_in.addEventListener("change", () => { state.date = date_in.value || null; load(); });
dept_in.addEventListener("change", () => { state.department = dept_in.value; load(); });
find_in.addEventListener("input", () => { state.find = find_in.value.trim().toLowerCase(); paint_filter(); });
q('[data-act="prev"]').addEventListener("click", () => step(-1));
q('[data-act="next"]').addEventListener("click", () => step(1));
q('[data-act="latest"]').addEventListener("click", () => { state.date = null; load(); });
q('[data-act="refresh"]').addEventListener("click", () => load());
q('[data-act="tool"]').addEventListener("click", () => frappe.set_route("attendance-checking-tool"));
function step(n) { if (state.date) { state.date = frappe.datetime.add_days(state.date, n); load(); } }
root.addEventListener("keydown", (e) => {
  if (/INPUT|SELECT|TEXTAREA/.test((e.target.tagName || ""))) return;
  if (e.key === "ArrowLeft") step(-1);
  if (e.key === "ArrowRight") step(1);
});

// ---------- drill-downs from the hero
const to_list = () => {
  const o = { attendance_date: state.date, docstatus: 1 };
  if (state.department) o.department = state.department;
  frappe.route_options = o;
  frappe.set_route("List", "Attendance");
};
qa("[data-go]").forEach((n) => n.addEventListener("click", () => {
  const g = n.dataset.go;
  if (g === "total") to_list();
  else if (g === "checked") records({ kind: "checked" }, __("Checked"));
  else if (g === "unchecked") records({ kind: "unchecked" }, __("Still to check"));
  else if (g === "who" || g === "recent") q('[data-sec="' + g + '"]').scrollIntoView({ behavior: "smooth", block: "start" });
}));

// ---------- load + render
let req = 0;
function load() {
  const my = ++req;
  root.classList.add("loading");
  frappe.xcall(API + "get_dashboard", { date: state.date, department: state.department || null })
    .then((d) => { if (my === req) render(d); })
    .catch(() => {})
    .finally(() => { if (my === req) root.classList.remove("loading"); });
}

function render(d) {
  state.data = d;
  state.date = d.date;
  date_in.value = d.date;
  put("day", esc(moment(d.date).format("dddd, D MMMM YYYY")) + (d.date === d.today ? " (today)" : ""));

  const p = pct(d.checked, d.total);
  put("checked", num(d.checked));
  put("total", num(d.total));
  put("unchecked", num(d.unchecked));
  put("people", num(d.checkers.length));
  put("last", d.checkers.length ? clock(d.checkers.map((c) => c.last_at).sort().pop()) : "–");
  put("pct", p + "%");
  q('[data-k="bar"]').style.width = p + "%";

  render_chips(d);
  render_register(d);
  render_who(d);
  render_hours(d);
  render_trend(d);
  render_status(d);
  render_recent(d);
  paint_filter();
}

function render_chips(d) {
  const chips = [{ s: "", label: __("Everyone"), n: d.total }]
    .concat(d.status.map((s) => ({ s: s.status, label: __(s.status), n: s.total })))
    .concat([{ s: "__left", label: __("Still to check"), n: d.unchecked }]);
  if (!chips.some((c) => c.s === state.status)) state.status = "";
  put("chips", chips.map((c) => `<button class="acd-chip" data-s="${esc(c.s)}" aria-pressed="${c.s === state.status}">${esc(c.label)}<b>${num(c.n)}</b></button>`).join(""));
  qa(".acd-chip").forEach((b) => b.addEventListener("click", () => {
    state.status = b.dataset.s;
    qa(".acd-chip").forEach((x) => x.setAttribute("aria-pressed", x === b));
    paint_filter();
  }));
}

function render_register(d) {
  if (!d.register.length) { put("register", `<p class="acd-empty">${__("No attendance has been recorded for this day yet. Pick another day or press Latest.")}</p>`); return; }
  const groups = [];
  const by = {};
  d.register.forEach((r) => { if (!by[r.d]) { by[r.d] = []; groups.push(r.d); } by[r.d].push(r); });
  // departments with the most left to check first
  groups.sort((a, b) => (by[b].filter((r) => !r.k).length - by[a].filter((r) => !r.k).length) || by[b].length - by[a].length);
  put("register", groups.map((g) => {
    const rows = by[g], done = rows.filter((r) => r.k).length, left = rows.length - done;
    const all = state.open[g] || state.find || state.status;
    const show = all ? rows : rows.slice(0, SQUARE_LIMIT);
    return `<div class="acd-dep" data-dept="${esc(g)}">
      <div class="acd-dep-name" title="${esc(g || __("No department"))}">${esc(dept_name(g))}<small>${left ? num(left) + " " + __("to check") : __("All checked")}</small></div>
      <div class="acd-dep-n ${left ? "" : "done"}"><b>${num(done)}</b>${__("of")} ${num(rows.length)}</div>
      <div><div class="acd-sq">${show.map((r) => `<i class="${r.k ? "k" : ""}" data-a="${esc(r.a)}" data-s="${esc(r.s)}" data-t="${esc((r.e + " " + r.n).toLowerCase())}" title="${esc(r.n)} (${esc(r.e)})&#10;${esc(__(r.s))}&#10;${r.k ? esc(__("Checked by {0}", [r.b || "-"])) : esc(__("Not checked"))}"></i>`).join("")}</div>
        ${rows.length > show.length ? `<button class="acd-b acd-more" data-more="${esc(g)}">${__("Show all {0}", [num(rows.length)])}</button>` : ""}</div>
    </div>`;
  }).join(""));
  qa(".acd-sq i").forEach((s) => s.addEventListener("click", () => frappe.set_route("Form", "Attendance", s.dataset.a)));
  qa(".acd-dep-name").forEach((n) => n.addEventListener("click", () => {
    const g = n.closest(".acd-dep").dataset.dept;
    records({ kind: "all", exact_department: g }, dept_name(g));
  }));
  qa("[data-more]").forEach((b) => b.addEventListener("click", () => { state.open[b.dataset.more] = 1; render_register(state.data); paint_filter(); }));
}

function paint_filter() {
  const reg = q(".acd-reg");
  const on = !!(state.find || state.status);
  if (on && state.data && el.querySelectorAll(".acd-more").length) { render_register(state.data); }
  reg.classList.toggle("filtering", on);
  if (!on) return;
  qa(".acd-dep").forEach((dep) => {
    let any = false;
    dep.querySelectorAll(".acd-sq i").forEach((s) => {
      const st = state.status === "__left" ? !s.classList.contains("k") : (!state.status || s.dataset.s === state.status);
      const hit = st && (!state.find || s.dataset.t.includes(state.find));
      s.classList.toggle("hit", hit);
      any = any || hit;
    });
    dep.classList.toggle("none", !any);
  });
}

function render_who(d) {
  if (!d.checkers.length) { put("who", `<p class="acd-empty">${__("Nobody has checked this day's attendance yet. Open the checking tool to start.")}</p>`); return; }
  put("who", d.checkers.map((c) => {
    const hrs = Math.max((moment(c.last_at) - moment(c.first_at)) / 3600000, 0);
    const pace = hrs >= 0.25 ? __("{0} an hour", [num(Math.round(c.n / hrs))]) : "";
    return `<div class="acd-row acd-who" data-user="${esc(c.user)}" title="${esc(__("Show what {0} checked", [c.name]))}">
      <div class="acd-av">${esc(initials(c.name))}</div>
      <div class="acd-nm"><b>${esc(c.name)}</b><small>${esc(c.user)}</small><div class="acd-share"><i style="width:${pct(c.n, d.checked)}%"></i></div></div>
      <div class="acd-num">${num(c.n)}<div class="acd-mut">${pct(c.n, d.checked)}%</div></div>
      <div class="acd-mut" style="text-align:right">${clock(c.first_at)}${c.first_at !== c.last_at ? " to " + clock(c.last_at) : ""}${pace ? "<br>" + pace : ""}</div>
    </div>`;
  }).join(""));
  qa(".acd-who").forEach((r) => r.addEventListener("click", () => {
    const c = d.checkers.find((x) => x.user === r.dataset.user);
    records({ kind: "checked", checked_by: r.dataset.user }, __("Checked by {0}", [c ? c.name : r.dataset.user]));
  }));
}

function render_hours(d) {
  if (!d.hours.length) { put("hours", `<p class="acd-empty">${__("Hours appear here once checks are saved.")}</p>`); return; }
  const W = 560, H = 180, B = 30, T = 16, n = d.hours.length, gw = W / Math.max(n, 6);
  const max = Math.max(...d.hours.map((h) => h.n));
  const y = (v) => ((H - B - T) * v) / max;
  let s = `<svg class="acd-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${__("Checks per hour")}"><line x1="0" x2="${W}" y1="${H - B}" y2="${H - B}"/>`;
  let prev_day = null;
  d.hours.forEach((h, i) => {
    const x = i * gw + gw * 0.18, w = gw * 0.64;
    const label = moment().hour(h.h).minute(0).format("h a");
    const day = h.day !== prev_day ? moment(h.day).format("D MMM") : "";
    prev_day = h.day;
    s += `<g class="col" data-day="${h.day}" data-h="${h.h}"><title>${num(h.n)} ${__("checked")} ${moment(h.day).format("D MMM")}, ${label}</title>
      <rect x="${i * gw}" y="0" width="${gw}" height="${H}" fill="transparent"/>
      <rect class="h" x="${x}" y="${H - B - y(h.n)}" width="${w}" height="${y(h.n)}" rx="2"/>
      <text class="v" x="${x + w / 2}" y="${H - B - y(h.n) - 5}">${num(h.n)}</text>
      <text x="${x + w / 2}" y="${H - B + 13}">${label}</text>
      <text x="${x + w / 2}" y="${H - 3}">${day}</text></g>`;
  });
  put("hours", s + "</svg>");
  qa('[data-k="hours"] .col').forEach((g) => g.addEventListener("click", () =>
    records({ kind: "checked", check_day: g.dataset.day, check_hour: g.dataset.h },
      __("Checked {0}, {1}", [moment(g.dataset.day).format("D MMM"), moment().hour(+g.dataset.h).format("h a")]))));
}

function render_trend(d) {
  const W = 560, H = 180, B = 30, T = 18, gw = W / d.trend.length;
  const max = Math.max(1, ...d.trend.map((t) => t.total));
  const y = (v) => ((H - B - T) * v) / max;
  let s = `<svg class="acd-svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${__("Last seven days")}"><line x1="0" x2="${W}" y1="${H - B}" y2="${H - B}"/>`;
  d.trend.forEach((t, i) => {
    const x = i * gw + gw * 0.2, w = gw * 0.6, base = H - B;
    s += `<g class="col" data-date="${t.date}"><title>${moment(t.date).format("ddd D MMM")}: ${num(t.checked)} ${__("of")} ${num(t.total)} ${__("checked")}</title>
      <rect x="${i * gw}" y="0" width="${gw}" height="${H}" fill="transparent"/>
      <rect class="t" x="${x}" y="${base - y(t.total)}" width="${w}" height="${y(t.total)}" rx="2"/>
      <rect class="c" x="${x}" y="${base - y(t.checked)}" width="${w}" height="${y(t.checked)}" rx="2"/>
      ${t.date === d.date ? `<rect class="on" x="${x - 3}" y="${base - y(t.total) - 3}" width="${w + 6}" height="${y(t.total) + 3}" rx="3"/>` : ""}
      <text class="v" x="${x + w / 2}" y="${base - y(t.total) - 7}">${t.total ? Math.round(pct(t.checked, t.total)) + "%" : ""}</text>
      <text x="${x + w / 2}" y="${H - 16}">${moment(t.date).format("ddd")}</text>
      <text x="${x + w / 2}" y="${H - 3}">${moment(t.date).format("D MMM")}</text></g>`;
  });
  put("trend", s + "</svg>");
  qa('[data-k="trend"] .col').forEach((g) => g.addEventListener("click", () => { state.date = g.dataset.date; load(); }));
}

function render_status(d) {
  if (!d.status.length) { put("status", `<p class="acd-empty">${__("No attendance for this day.")}</p>`); return; }
  put("status", d.status.map((s) => `
    <div class="acd-st" data-status="${esc(s.status)}" title="${esc(__("Show {0} records", [s.status]))}">
      <div class="acd-nm"><b>${esc(__(s.status))}</b><small>${num(s.total - s.checked)} ${__("to check")}</small></div>
      <div class="acd-mini"><i style="width:${pct(s.checked, s.total)}%"></i></div>
      <div class="acd-num" style="font-size:14px">${num(s.checked)}<span class="acd-mut"> / ${num(s.total)}</span></div>
    </div>`).join(""));
  qa(".acd-st").forEach((r) => r.addEventListener("click", () => records({ kind: "all", status: r.dataset.status }, __(r.dataset.status))));
}

function render_recent(d) {
  if (!d.recent.length) { put("recent", `<p class="acd-empty">${__("No checks saved for this day yet.")}</p>`); return; }
  put("recent", d.recent.map((r) => `
    <div class="acd-row acd-rec" data-att="${esc(r.attendance)}" title="${esc(__("Open the attendance record"))}">
      <div class="acd-nm"><b>${esc(r.employee_name)}</b><small>${esc(r.employee)}, ${esc(dept_name(r.department))}</small></div>
      <div class="acd-nm"><b>${esc(r.name)}</b><small>${esc(__(r.status))}</small></div>
      <div class="acd-mut" style="text-align:right">${moment(r.checked_at).format("D MMM, h:mm a")}</div>
    </div>`).join(""));
  qa(".acd-rec").forEach((r) => r.addEventListener("click", () => frappe.set_route("Form", "Attendance", r.dataset.att)));
}

// ---------- drill-down dialog
function records(opts, title) {
  const args = Object.assign({ date: state.date, department: state.department || null, kind: "all" }, opts);
  if (opts.exact_department !== undefined) args.department = null;
  frappe.xcall(API + "get_records", args).then((rows) => {
    const dlg = new frappe.ui.Dialog({
      title: `${title}: ${moment(state.date).format("D MMM YYYY")} (${num(rows.length)})`,
      size: "extra-large",
      fields: [{ fieldtype: "Data", fieldname: "q", placeholder: __("Search by name, ID, department or checker") }, { fieldtype: "HTML", fieldname: "list" }],
      primary_action_label: __("Open checking tool"),
      primary_action() { dlg.hide(); frappe.set_route("attendance-checking-tool"); },
    });
    const paint = (term) => {
      term = (term || "").toLowerCase();
      const list = rows.filter((r) => !term || [r.employee, r.employee_name, r.department, r.checked_by].join(" ").toLowerCase().includes(term));
      dlg.fields_dict.list.$wrapper.html(list.length ? `
        <div style="max-height:60vh;overflow:auto">
        <table class="table table-sm table-hover" style="font-size:13px;margin:0">
          <thead style="position:sticky;top:0;background:var(--card-bg)"><tr>
            <th>${__("ID")}</th><th>${__("Name")}</th><th>${__("Department")}</th><th>${__("Status")}</th>
            <th>${__("In")}</th><th>${__("Out")}</th><th>${__("Checked by")}</th><th>${__("Checked at")}</th></tr></thead>
          <tbody>${list.map((r) => `<tr data-att="${esc(r.attendance)}" style="cursor:pointer">
            <td>${esc(r.employee)}</td><td><b>${esc(r.employee_name)}</b></td><td>${esc(dept_name(r.department))}</td>
            <td>${esc(__(r.status))}</td><td>${esc(r.in_time)}</td><td>${esc(r.out_time)}</td>
            <td>${r.checked_by ? esc(r.checked_by) : `<span style="color:#7b1e2b;font-weight:600">${__("Not checked")}</span>`}</td>
            <td>${r.checked_at ? moment(r.checked_at).format("D MMM, h:mm a") : ""}</td></tr>`).join("")}</tbody>
        </table></div>` : `<p class="text-muted" style="padding:24px 4px">${__("No records match this search.")}</p>`);
      dlg.fields_dict.list.$wrapper.find("tr[data-att]").on("click", function () { dlg.hide(); frappe.set_route("Form", "Attendance", this.dataset.att); });
    };
    dlg.fields_dict.q.$input.on("input", (e) => paint(e.target.value));
    paint("");
    dlg.show();
  });
}

// ---------- live: refresh when anyone saves checks in the Attendance Checking Tool
if (window.__acd_rt) frappe.realtime.off("attendance_checked", window.__acd_rt);
window.__acd_rt = () => { if (el.isConnected) load(); };
frappe.realtime.on("attendance_checked", window.__acd_rt);

load();
"""
