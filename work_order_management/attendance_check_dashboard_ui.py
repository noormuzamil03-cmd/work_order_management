# Copyright (c) 2026, ATS Synthetic (Pvt) Ltd
# HTML / CSS / JS of the "Attendance Check Dashboard" custom block (see attendance_check_dashboard.build).
#
# Layout: header with day / department controls, one summary band (progress of the day),
# departments table next to "who checked", then hourly activity, last seven days, status
# and the latest checks. One accent colour (ATS maroon), tables aligned on a single grid.
# Every number, row and bar opens the records behind it.

BLOCK_HTML = """
<div class="acd" tabindex="-1">
  <header class="acd-head">
    <div>
      <h2 class="acd-h1">Attendance check</h2>
      <p class="acd-meta"><span data-k="day"></span><span class="acd-live" title="Refreshes by itself when anyone saves checks in the Attendance Checking Tool"><i></i>Live</span></p>
    </div>
    <div class="acd-ctl">
      <div class="acd-seg">
        <button class="acd-b ico" data-act="prev" title="Previous day (←)" aria-label="Previous day">&#8249;</button>
        <input class="acd-i date" type="date" data-f="date" aria-label="Day">
        <button class="acd-b ico" data-act="next" title="Next day (→)" aria-label="Next day">&#8250;</button>
      </div>
      <button class="acd-b" data-act="latest" title="Latest day with attendance">Latest</button>
      <select class="acd-i dept" data-f="department" aria-label="Department"><option value="">All departments</option></select>
      <button class="acd-b ico" data-act="refresh" title="Refresh" aria-label="Refresh">&#8635;</button>
      <button class="acd-b main" data-act="tool">Open checking tool</button>
    </div>
  </header>

  <section class="acd-sum">
    <button class="acd-stat lead" data-go="checked" title="Show checked records">
      <span class="lbl">Checked</span>
      <span class="val"><b data-k="checked">–</b><em data-k="pct"></em></span>
      <span class="bar"><i data-k="bar"></i></span>
      <span class="sub" data-k="of">&nbsp;</span>
    </button>
    <button class="acd-stat" data-go="total" title="Open the attendance list">
      <span class="lbl">Total attendance</span><span class="val"><b data-k="total">–</b></span><span class="sub" data-k="depts">&nbsp;</span>
    </button>
    <button class="acd-stat warn" data-go="unchecked" title="Show records still to check">
      <span class="lbl">Still to check</span><span class="val"><b data-k="unchecked">–</b></span><span class="sub">View the list</span>
    </button>
    <button class="acd-stat" data-go="who" title="Who checked">
      <span class="lbl">Checked by</span><span class="val"><b data-k="people">–</b></span><span class="sub" data-k="last">&nbsp;</span>
    </button>
  </section>

  <div class="acd-cols even">
    <section class="acd-card">
      <div class="acd-ch"><h3>Last seven days</h3><span class="acd-legend"><i class="t"></i>Attendance <i class="c"></i>Checked</span></div>
      <div data-k="trend"></div>
    </section>
    <section class="acd-card">
      <div class="acd-ch"><h3>By status</h3></div>
      <table class="acd-tbl">
        <thead><tr><th>Status</th><th class="n">Total</th><th class="n">Checked</th><th class="n">Left</th><th class="p">Progress</th></tr></thead>
        <tbody data-k="status_body"></tbody>
      </table>
    </section>
  </div>

  <div class="acd-cols">
    <section class="acd-card wide">
      <div class="acd-ch"><h3>Departments</h3><input class="acd-i find" type="search" data-f="find" placeholder="Search department" aria-label="Search department"></div>
      <div class="acd-tbl-wrap"><table class="acd-tbl">
        <thead><tr>
          <th data-sort="name">Department</th><th class="n" data-sort="total">Total</th>
          <th class="n" data-sort="checked">Checked</th><th class="n" data-sort="left">Left</th><th class="p" data-sort="pct">Progress</th>
        </tr></thead>
        <tbody data-k="depts_body"></tbody>
      </table></div>
    </section>
    <section class="acd-card" data-sec="who">
      <div class="acd-ch"><h3>Who checked</h3></div>
      <div data-k="who"></div>
      <div class="acd-ch sub"><h3>Checks by hour</h3></div>
      <div data-k="hours"></div>
    </section>
  </div>

  <section class="acd-card">
    <div class="acd-ch"><h3>Latest checks</h3></div>
    <table class="acd-tbl">
      <thead><tr><th>Employee</th><th>Department</th><th>Status</th><th>Checked by</th><th class="n">Time</th></tr></thead>
      <tbody data-k="recent_body"></tbody>
    </table>
  </section>
</div>
"""

BLOCK_CSS = """
:host { display:block; }
.acd {
  --accent:#7b1e2b; --accent-hover:#93283a; --accent-txt:#7b1e2b; --accent-soft:rgba(123,30,43,.08);
  --warn:#a3570c;
  --ink:var(--text-color, #1f2328); --muted:var(--text-muted, #6b7280);
  --line:var(--border-color, #e5e7eb); --surface:var(--card-bg, #fff); --hover:var(--subtle-fg, #f6f7f8);
  --track:var(--border-color, #e9ebee);
  color:var(--ink); font-family:var(--font-stack, Inter, system-ui, sans-serif);
  font-size:13.5px; line-height:1.45; font-variant-numeric:tabular-nums; outline:none; padding:4px 0 8px;
}
:host-context([data-theme="dark"]) .acd { --accent-txt:#ea8b97; --accent-soft:rgba(234,139,151,.12); --warn:#e0a35c; }
.acd * { box-sizing:border-box; }
.acd h2, .acd h3, .acd p { margin:0; }
.acd :focus-visible { outline:2px solid var(--accent); outline-offset:2px; }

/* header */
.acd-head { display:flex; justify-content:space-between; align-items:center; gap:16px; flex-wrap:wrap; margin-bottom:20px; }
.acd-h1 { font-size:22px; font-weight:700; letter-spacing:-.3px; }
.acd-meta { margin-top:3px; color:var(--muted); display:flex; gap:12px; align-items:center; }
.acd-live { display:inline-flex; align-items:center; gap:6px; font-size:12px; font-weight:600; color:var(--accent-txt); }
.acd-live i { width:6px; height:6px; border-radius:50%; background:currentColor; animation:acd-blink 2.4s ease-in-out infinite; }
@keyframes acd-blink { 50% { opacity:.3; } }
.acd-ctl { display:flex; gap:8px; align-items:center; flex-wrap:wrap; }
.acd-seg { display:flex; }
.acd-seg > * { border-radius:0; margin-left:-1px; }
.acd-seg > :first-child { border-radius:6px 0 0 6px; margin-left:0; }
.acd-seg > :last-child { border-radius:0 6px 6px 0; }
.acd-i, .acd-b { height:32px; border:1px solid var(--line); background:var(--surface); color:var(--ink); border-radius:6px; padding:0 10px; font:inherit; font-size:13px; }
.acd-i.date { width:140px; }
.acd-i.dept { max-width:220px; }
.acd-b { cursor:pointer; font-weight:500; }
.acd-b:hover { background:var(--hover); }
.acd-b.ico { width:32px; padding:0; font-size:17px; }
.acd-b.main { background:var(--accent); border-color:var(--accent); color:#fff; padding:0 14px; }
.acd-b.main:hover { background:var(--accent-hover); }

/* summary band */
.acd-sum { display:grid; grid-template-columns:1.6fr 1fr 1fr 1fr; border:1px solid var(--line); border-radius:10px; background:var(--surface); margin-bottom:20px; overflow:hidden; }
.acd-stat { all:unset; box-sizing:border-box; display:flex; flex-direction:column; gap:4px; padding:16px 20px; cursor:pointer; border-left:1px solid var(--line); }
.acd-stat:first-child { border-left:0; }
.acd-stat:hover { background:var(--hover); }
.acd-stat:focus-visible { outline:2px solid var(--accent); outline-offset:-2px; }
.acd-stat .lbl { font-size:12.5px; color:var(--muted); font-weight:500; }
.acd-stat .val { display:flex; align-items:baseline; gap:10px; }
.acd-stat .val b { font-size:28px; font-weight:700; letter-spacing:-.5px; color:var(--ink); }
.acd-stat .val em { font-style:normal; font-size:14px; font-weight:600; color:var(--accent-txt); }
.acd-stat .sub { font-size:12px; color:var(--muted); }
.acd-stat.lead .val b { color:var(--accent-txt); }
.acd-stat.warn .val b { color:var(--warn); }
.acd-stat .bar { display:block; height:6px; background:var(--track); border-radius:3px; overflow:hidden; margin:4px 0 2px; }
.acd-stat .bar i { display:block; height:100%; width:0; background:var(--accent); border-radius:3px; transition:width .6s ease; }

/* cards */
.acd-cols { display:grid; grid-template-columns:minmax(0,1.7fr) minmax(0,1fr); gap:20px; margin-bottom:20px; }
.acd-cols.even { grid-template-columns:1fr 1fr; }
.acd-card { border:1px solid var(--line); border-radius:10px; background:var(--surface); padding:16px 18px; min-width:0; margin-bottom:0; }
.acd > .acd-card { margin-bottom:20px; }
.acd-ch { display:flex; justify-content:space-between; align-items:center; gap:12px; margin-bottom:10px; }
.acd-ch.sub { margin-top:18px; padding-top:14px; border-top:1px solid var(--line); }
.acd-ch h3 { font-size:14px; font-weight:650; }
.acd-i.find { height:30px; width:200px; }
.acd-legend { font-size:12px; color:var(--muted); display:flex; align-items:center; gap:6px; }
.acd-legend i { width:10px; height:10px; border-radius:2px; display:inline-block; margin-left:8px; }
.acd-legend i.t { background:var(--track); } .acd-legend i.c { background:var(--accent); }

/* tables */
.acd-tbl-wrap { max-height:420px; overflow:auto; }
.acd-tbl { width:100%; border-collapse:collapse; }
.acd-tbl th { text-align:left; font-size:12px; font-weight:600; color:var(--muted); padding:8px 10px; border-bottom:1px solid var(--line); background:var(--surface); position:sticky; top:0; z-index:1; white-space:nowrap; }
.acd-tbl th[data-sort] { cursor:pointer; user-select:none; }
.acd-tbl th[data-sort]:hover { color:var(--ink); }
.acd-tbl th.on::after { content:" \\2193"; }
.acd-tbl th.on.asc::after { content:" \\2191"; }
.acd-tbl td { padding:9px 10px; border-bottom:1px solid var(--line); vertical-align:middle; }
.acd-tbl tbody tr { cursor:pointer; }
.acd-tbl tbody tr:hover td { background:var(--hover); }
.acd-tbl tbody tr:last-child td { border-bottom:0; }
.acd-tbl .n { text-align:right; width:78px; }
.acd-tbl .p { width:170px; }
.acd-tbl td b { font-weight:600; }
.acd-tbl td small { display:block; color:var(--muted); font-size:12px; }
.acd-tbl td.left { color:var(--warn); font-weight:600; }
.acd-tbl td.zero { color:var(--muted); font-weight:400; }
.acd-prog { display:flex; align-items:center; gap:8px; }
.acd-prog span { flex:1; height:6px; background:var(--track); border-radius:3px; overflow:hidden; }
.acd-prog span i { display:block; height:100%; background:var(--accent); border-radius:3px; }
.acd-prog em { font-style:normal; font-size:12px; color:var(--muted); width:40px; text-align:right; }
.acd-tag { display:inline-block; font-size:11.5px; font-weight:600; padding:1px 8px; border-radius:10px; background:var(--hover); color:var(--muted); }
.acd-tag.done { background:var(--accent-soft); color:var(--accent-txt); }

/* who checked */
.acd-who { display:grid; grid-template-columns:32px minmax(0,1fr) auto; gap:12px; align-items:center; padding:9px 6px; border-radius:6px; cursor:pointer; }
.acd-who:hover { background:var(--hover); }
.acd-who + .acd-who { border-top:1px solid var(--line); border-radius:0; }
.acd-av { width:32px; height:32px; border-radius:50%; background:var(--accent-soft); color:var(--accent-txt); display:flex; align-items:center; justify-content:center; font-size:12px; font-weight:700; }
.acd-who b { display:block; font-weight:600; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.acd-who small { color:var(--muted); font-size:12px; }
.acd-who .cnt { text-align:right; }
.acd-who .cnt b { font-size:16px; }

/* charts */
.acd-svg { width:100%; height:auto; display:block; }
.acd-svg .col { cursor:pointer; }
.acd-svg .col:hover .t, .acd-svg .col:hover .c { opacity:.8; }
.acd-svg .t { fill:var(--track); } .acd-svg .c { fill:var(--accent); }
.acd-svg .base { stroke:var(--line); }
.acd-svg .sel { fill:none; stroke:var(--ink); stroke-width:1.2; stroke-dasharray:3 2; }
.acd-svg text { fill:var(--muted); font-size:11px; text-anchor:middle; font-family:inherit; }
.acd-svg text.v { fill:var(--ink); font-weight:600; }
.acd-empty { color:var(--muted); padding:14px 4px; }

.acd.loading [data-k] { opacity:.55; transition:opacity .2s; }
@media (max-width: 1100px) { .acd-cols, .acd-cols.even { grid-template-columns:1fr; } .acd-sum { grid-template-columns:1fr 1fr; } .acd-stat:nth-child(3) { border-left:0; } .acd-stat:nth-child(n+3) { border-top:1px solid var(--line); } }
@media (max-width: 600px) { .acd-sum { grid-template-columns:1fr; } .acd-stat { border-left:0; border-top:1px solid var(--line); } .acd-tbl .p { display:none; } }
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
const clock = (d) => (d ? moment(d).format("h:mm a") : "");
const dept_name = (d) => (d || "No department").replace(/ - [^-]+$/, "");
const prog = (a, b) => `<div class="acd-prog"><span><i style="width:${pct(a, b)}%"></i></span><em>${Math.round(pct(a, b))}%</em></div>`;
const empty_row = (cols, msg) => `<tr><td colspan="${cols}" class="acd-empty">${esc(msg)}</td></tr>`;

const state = { date: null, department: "", data: null, find: "", sort: "left", asc: false };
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
find_in.addEventListener("input", () => { state.find = find_in.value.trim().toLowerCase(); render_depts(); });
q('[data-act="prev"]').addEventListener("click", () => step(-1));
q('[data-act="next"]').addEventListener("click", () => step(1));
q('[data-act="latest"]').addEventListener("click", () => { state.date = null; load(); });
q('[data-act="refresh"]').addEventListener("click", () => load());
q('[data-act="tool"]').addEventListener("click", () => frappe.set_route("attendance-checking-tool"));
function step(n) { if (state.date) { state.date = frappe.datetime.add_days(state.date, n); load(); } }
root.addEventListener("keydown", (e) => {
  if (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName || "")) return;
  if (e.key === "ArrowLeft") step(-1);
  if (e.key === "ArrowRight") step(1);
});
qa("th[data-sort]").forEach((th) => th.addEventListener("click", () => {
  const k = th.dataset.sort;
  state.asc = state.sort === k ? !state.asc : k === "name";
  state.sort = k;
  render_depts();
}));

// ---------- summary band
qa("[data-go]").forEach((n) => n.addEventListener("click", () => {
  const g = n.dataset.go;
  if (g === "total") {
    const o = { attendance_date: state.date, docstatus: 1 };
    if (state.department) o.department = state.department;
    frappe.route_options = o;
    frappe.set_route("List", "Attendance");
  } else if (g === "checked") records({ kind: "checked" }, __("Checked"));
  else if (g === "unchecked") records({ kind: "unchecked" }, __("Still to check"));
  else if (g === "who") q('[data-sec="who"]').scrollIntoView({ behavior: "smooth", block: "start" });
}));

// ---------- load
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
  put("pct", d.total ? p + "%" : "");
  q('[data-k="bar"]').style.width = p + "%";
  put("of", d.total ? __("of {0} records", [num(d.total)]) : __("No attendance on this day yet"));
  put("total", num(d.total));
  put("depts", d.total ? __("{0} departments", [num(d.departments.length)]) : "&nbsp;");
  put("unchecked", num(d.unchecked));
  put("people", num(d.checkers.length));
  put("last", d.checkers.length ? __("Last check at {0}", [clock(d.checkers.map((c) => c.last_at).sort().pop())]) : __("Nobody yet"));

  render_depts();
  render_who(d);
  render_hours(d);
  render_trend(d);
  render_status(d);
  render_recent(d);
}

function render_depts() {
  const d = state.data;
  if (!d) return;
  const key = { name: (x) => dept_name(x.department).toLowerCase(), total: (x) => x.total, checked: (x) => x.checked,
    left: (x) => x.total - x.checked, pct: (x) => pct(x.checked, x.total) }[state.sort];
  const rows = d.departments
    .filter((x) => !state.find || (x.department || "").toLowerCase().includes(state.find))
    .sort((a, b) => { const A = key(a), B = key(b); return (A > B ? 1 : A < B ? -1 : 0) * (state.asc ? 1 : -1); });
  qa("th[data-sort]").forEach((th) => { th.classList.toggle("on", th.dataset.sort === state.sort); th.classList.toggle("asc", th.dataset.sort === state.sort && state.asc); });
  put("depts_body", rows.length ? rows.map((x) => {
    const left = x.total - x.checked;
    return `<tr data-dept="${esc(x.department)}" title="${esc(__("Show the records of {0}", [x.department || __("No department")]))}">
      <td><b>${esc(dept_name(x.department))}</b></td>
      <td class="n">${num(x.total)}</td>
      <td class="n">${num(x.checked)}</td>
      <td class="n ${left ? "left" : "zero"}">${left ? num(left) : `<span class="acd-tag done">${__("Done")}</span>`}</td>
      <td class="p">${prog(x.checked, x.total)}</td></tr>`;
  }).join("") : empty_row(5, d.departments.length ? __("No department matches this search") : __("No attendance on this day")));
  qa('[data-k="depts_body"] tr[data-dept]').forEach((tr) => tr.addEventListener("click", () => {
    const g = tr.dataset.dept, x = d.departments.find((y) => y.department === g);
    const left = x ? x.total - x.checked : 0;
    records({ kind: left ? "unchecked" : "all", exact_department: g }, dept_name(g) + (left ? ": " + __("still to check") : ""));
  }));
}

function render_who(d) {
  if (!d.checkers.length) { put("who", `<p class="acd-empty">${__("Nobody has checked this day's attendance yet.")}</p>`); return; }
  put("who", d.checkers.map((c) => {
    const hrs = Math.max((moment(c.last_at) - moment(c.first_at)) / 3600000, 0);
    const pace = hrs >= 0.25 ? ", " + __("{0} per hour", [num(Math.round(c.n / hrs))]) : "";
    return `<div class="acd-who" data-user="${esc(c.user)}" title="${esc(__("Show what {0} checked", [c.name]))}">
      <div class="acd-av">${esc(initials(c.name))}</div>
      <div><b>${esc(c.name)}</b><small>${clock(c.first_at)}${c.first_at !== c.last_at ? " – " + clock(c.last_at) : ""}${pace}</small></div>
      <div class="cnt"><b>${num(c.n)}</b><small>${Math.round(pct(c.n, d.checked))}%</small></div>
    </div>`;
  }).join(""));
  qa(".acd-who").forEach((r) => r.addEventListener("click", () => {
    const c = d.checkers.find((x) => x.user === r.dataset.user);
    records({ kind: "checked", checked_by: r.dataset.user }, __("Checked by {0}", [c ? c.name : r.dataset.user]));
  }));
}

function bars(items, opts) {
  // items: [{label, sub, total, value, key, selected}] ; single series when total is null
  const W = opts.w || 520, H = opts.h || 170, B = 34, T = 18, n = Math.max(items.length, opts.min || 1), gw = W / n;
  const max = Math.max(1, ...items.map((i) => (i.total != null ? i.total : i.value)));
  const y = (v) => ((H - B - T) * v) / max;
  let s = `<svg class="acd-svg" viewBox="0 0 ${W} ${H}" role="img"><line class="base" x1="0" x2="${W}" y1="${H - B}" y2="${H - B}"/>`;
  items.forEach((it, i) => {
    const w = Math.min(gw * 0.56, 46), x = i * gw + (gw - w) / 2, base = H - B;
    const top = it.total != null ? it.total : it.value;
    s += `<g class="col" data-key="${esc(it.key)}"><title>${esc(it.title)}</title>
      <rect x="${i * gw}" y="0" width="${gw}" height="${H}" fill="transparent"/>
      ${it.total != null ? `<rect class="t" x="${x}" y="${base - y(it.total)}" width="${w}" height="${y(it.total)}" rx="3"/>` : ""}
      <rect class="c" x="${x}" y="${base - y(it.value)}" width="${w}" height="${y(it.value)}" rx="3"/>
      ${it.selected ? `<rect class="sel" x="${x - 4}" y="${base - y(top) - 4}" width="${w + 8}" height="${y(top) + 4}" rx="4"/>` : ""}
      <text class="v" x="${x + w / 2}" y="${base - y(top) - 6}">${esc(it.top_label)}</text>
      <text x="${x + w / 2}" y="${H - 19}">${esc(it.label)}</text>
      <text x="${x + w / 2}" y="${H - 5}">${esc(it.sub || "")}</text></g>`;
  });
  return s + "</svg>";
}

function render_hours(d) {
  if (!d.hours.length) { put("hours", `<p class="acd-empty">${__("Appears once checks are saved.")}</p>`); return; }
  let prev = null;
  put("hours", bars(d.hours.map((h) => {
    const lbl = moment().hour(h.h).minute(0).format("h a"), day = h.day !== prev ? moment(h.day).format("D MMM") : "";
    prev = h.day;
    return { key: h.day + "|" + h.h, label: lbl, sub: day, value: h.n, total: null, top_label: num(h.n),
      title: __("{0} checked on {1} at {2}", [num(h.n), moment(h.day).format("D MMM"), lbl]) };
  }), { w: 380, h: 150, min: 5 }));
  qa('[data-k="hours"] .col').forEach((g) => g.addEventListener("click", () => {
    const [day, h] = g.dataset.key.split("|");
    records({ kind: "checked", check_day: day, check_hour: h }, __("Checked on {0} at {1}", [moment(day).format("D MMM"), moment().hour(+h).minute(0).format("h a")]));
  }));
}

function render_trend(d) {
  put("trend", bars(d.trend.map((t) => ({
    key: t.date, label: moment(t.date).format("ddd"), sub: moment(t.date).format("D MMM"), total: t.total, value: t.checked,
    selected: t.date === d.date, top_label: t.total ? Math.round(pct(t.checked, t.total)) + "%" : "",
    title: __("{0}: {1} of {2} checked", [moment(t.date).format("ddd D MMM"), num(t.checked), num(t.total)]),
  })), { h: 190 }));
  qa('[data-k="trend"] .col').forEach((g) => g.addEventListener("click", () => { state.date = g.dataset.key; load(); }));
}

function render_status(d) {
  put("status_body", d.status.length ? d.status.map((s) => {
    const left = s.total - s.checked;
    return `<tr data-status="${esc(s.status)}" title="${esc(__("Show {0} records", [s.status]))}">
      <td><b>${esc(__(s.status))}</b></td><td class="n">${num(s.total)}</td><td class="n">${num(s.checked)}</td>
      <td class="n ${left ? "left" : "zero"}">${num(left)}</td><td class="p">${prog(s.checked, s.total)}</td></tr>`;
  }).join("") : empty_row(5, __("No attendance on this day")));
  qa('[data-k="status_body"] tr[data-status]').forEach((tr) => tr.addEventListener("click", () => records({ kind: "all", status: tr.dataset.status }, __(tr.dataset.status))));
}

function render_recent(d) {
  put("recent_body", d.recent.length ? d.recent.map((r) => `
    <tr data-att="${esc(r.attendance)}" title="${esc(__("Open the attendance record"))}">
      <td><b>${esc(r.employee_name)}</b><small>${esc(r.employee)}</small></td>
      <td>${esc(dept_name(r.department))}</td><td>${esc(__(r.status))}</td><td>${esc(r.name)}</td>
      <td class="n" style="width:150px;white-space:nowrap">${moment(r.checked_at).format("D MMM, h:mm a")}</td></tr>`).join("")
    : empty_row(5, __("No checks saved for this day yet")));
  qa('[data-k="recent_body"] tr[data-att]').forEach((tr) => tr.addEventListener("click", () => frappe.set_route("Form", "Attendance", tr.dataset.att)));
}

// ---------- drill-down dialog
function records(opts, title) {
  const args = Object.assign({ date: state.date, department: state.department || null, kind: "all" }, opts);
  if (opts.exact_department !== undefined) args.department = null;
  frappe.xcall(API + "get_records", args).then((rows) => {
    const dlg = new frappe.ui.Dialog({
      title: `${title} (${num(rows.length)}), ${moment(state.date).format("D MMM YYYY")}`,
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
            <td>${r.checked_by ? esc(r.checked_by) : `<span class="text-muted">${__("Not checked")}</span>`}</td>
            <td>${r.checked_at ? moment(r.checked_at).format("D MMM, h:mm a") : ""}</td></tr>`).join("")}</tbody>
        </table></div>` : `<p class="text-muted" style="padding:24px 4px">${__("No records match this search.")}</p>`);
      dlg.fields_dict.list.$wrapper.find("tr[data-att]").on("click", function () { dlg.hide(); frappe.set_route("Form", "Attendance", this.dataset.att); });
    };
    dlg.fields_dict.q.$input.on("input", (e) => paint(e.target.value));
    paint("");
    dlg.show();
  });
}

// ---------- live refresh when anyone saves checks in the Attendance Checking Tool
if (window.__acd_rt) frappe.realtime.off("attendance_checked", window.__acd_rt);
window.__acd_rt = () => { if (el.isConnected) load(); };
frappe.realtime.on("attendance_checked", window.__acd_rt);

load();
"""
