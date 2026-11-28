# Copyright (c) 2026, ATS Synthetic
"""Work Order Management workspace: command center, number cards, charts, shortcuts.

Chalane ka tareeqa (ek dafa):
    bench --site atshr.com execute work_order_management.workspace_v2.build
Dobara chalane se sab update ho jata hai (duplicate nahi banta).
"""

import json

import frappe

WS = "Work Order Management"
MODULE = "Work Order Management"
SLIP = "Work Order Slip"
BLOCK = "WOM Command Center"


def _filters(*conds):
    return json.dumps([[SLIP, *c, False] for c in conds])


SUBMITTED = ("docstatus", "=", 1)
# Open = kaam abhi baqi (department ke paas). "Pending Approval" = kaam ho chuka, approver ke paas.
OPEN = ("work_status", "not in", ["Completed", "Pending Approval"])

NUMBER_CARDS = [
    ("WOS Not Started", "Blue", _filters(SUBMITTED, ("work_status", "=", "Not Started"))),
    ("WOS In Progress", "Orange", _filters(SUBMITTED, ("work_status", "=", "In Progress"))),
    ("WOS Urgent Open", "Red", _filters(SUBMITTED, OPEN, ("priority", "in", ["Urgent", "Emergency"]))),
]
CARD_LABELS = {
    "WOS Not Started": "Not Started",
    "WOS In Progress": "In Progress",
    "WOS Urgent Open": "Urgent / Emergency (open)",
    "WOS Completed This Month": "Completed This Month",
    "WOS Raised Today": "Raised Today",
    "WOS Awaiting Approval": "Work Done · Awaiting Approval",
}

CHARTS = [
    {
        "chart_name": "WOS Daily Trend",
        "chart_type": "Count",
        "type": "Line",
        "timeseries": 1,
        "based_on": "date",
        "timespan": "Last Month",
        "time_interval": "Daily",
        "filters_json": _filters(("docstatus", "!=", 2)),
    },
]
CHART_LABELS = {
    "WOS by Status": "Work Orders by Status",
    "WOS Open by Department": "Pending Work by Department (approval excluded)",
    "WOS Daily Trend": "Work Orders Raised (last 30 days)",
    "WOS Open by Priority": "Pending Work by Priority",
}

EXTRA_SHORTCUTS = [
    {"type": "DocType", "link_to": "HSE Register", "label": "New HSE Register", "doc_view": "New", "color": "Green"},
    {"type": "DocType", "link_to": "HSE Register", "label": "HSE Register", "doc_view": "List", "color": "Grey"},
]

BLOCK_HTML = """
<div class="wom">
  <div class="wom-hero">
    <div class="wom-hero-l">
      <div class="wom-eyebrow">Work Order Management</div>
      <div class="wom-hello">Welcome</div>
      <div class="wom-date"></div>
    </div>
    <div class="wom-actions">
      <button class="wom-btn primary" data-new="Work Order Slip">+ New Work Order Slip</button>
      <button class="wom-btn" data-new="HSE Register">+ HSE Register</button>
      <button class="wom-btn" data-new="Work Permit">+ Work Permit</button>
    </div>
  </div>

  <div class="wom-kpis">
    <button class="wom-kpi k-pending" data-go="pending">
      <span class="t">Pending work</span><span class="v" data-k="pending">–</span>
      <span class="n">Not done yet (departments)</span></button>
    <button class="wom-kpi k-urgent" data-go="urgent">
      <span class="t">Urgent / Emergency</span><span class="v" data-k="urgent">–</span>
      <span class="n">Pending, high priority</span></button>
    <button class="wom-kpi k-wait" data-go="awaiting">
      <span class="t">Awaiting approval</span><span class="v" data-k="awaiting">–</span>
      <span class="n" data-k="awaiting_note">Done, with the approver</span></button>
    <div class="wom-kpi k-repair">
      <span class="t">Avg repair time</span><span class="v" data-k="avg_repair">–</span>
      <span class="n" data-k="avg_note">Last 30 days</span></div>
    <div class="wom-kpi k-approval">
      <span class="t">Avg approval wait</span><span class="v" data-k="avg_wait">–</span>
      <span class="n">Last 30 days</span></div>
  </div>

  <div class="wom-grid">
    <section class="wom-card wom-snap">
      <div class="wom-card-h">
        <div><div class="wom-title wom-snap-title">My department</div><div class="wom-sub wom-snap-sub">Loading…</div></div>
        <select class="wom-select" title="Department"></select>
      </div>
      <div class="wom-snap-body"><div class="wom-empty">Loading…</div></div>
    </section>
    <section class="wom-card">
      <div class="wom-card-h">
        <div><div class="wom-title">By department</div><div class="wom-sub wom-total">Loading…</div></div>
      </div>
      <div class="wom-legend"><span><i class="lg-u"></i>Urgent</span><span><i class="lg-p"></i>Pending</span><span><i class="lg-w"></i>Awaiting approval</span></div>
      <div class="wom-bars"><div class="wom-empty">Loading…</div></div>
    </section>
    <section class="wom-card wom-wide">
      <div class="wom-card-h">
        <div><div class="wom-title">Work done · waiting for approval</div>
          <div class="wom-sub wom-wait-sub">Loading…</div></div>
        <button class="wom-link" data-awaiting>View all</button>
      </div>
      <div class="wom-list wom-wait"><div class="wom-empty">Loading…</div></div>
    </section>
  </div>
</div>
"""

BLOCK_CSS = """
.wom { color: var(--text-color); font-size: 13px; }
.wom * { box-sizing: border-box; }
.wom button { font: inherit; }
.wom-hero { display:flex; flex-wrap:wrap; gap:16px; align-items:center; justify-content:space-between;
  padding:18px 20px; border-radius:14px; border:1px solid var(--border-color);
  background: linear-gradient(120deg, color-mix(in srgb, var(--blue-500, #3b82f6) 14%, var(--card-bg, #fff)), var(--card-bg, #fff) 65%); }
.wom-eyebrow { font-size:11px; letter-spacing:.08em; text-transform:uppercase; color:var(--text-muted); }
.wom-hello { font-size:20px; font-weight:700; margin-top:2px; }
.wom-date { font-size:13px; color:var(--text-muted); margin-top:2px; }
.wom-actions { display:flex; flex-wrap:wrap; gap:8px; }
.wom-btn { font-size:13px; font-weight:600; padding:8px 14px; border-radius:8px; cursor:pointer;
  border:1px solid var(--border-color); background:var(--card-bg, #fff); color:var(--text-color); }
.wom-btn:hover { border-color: var(--blue-500, #3b82f6); }
.wom-btn.primary { background:var(--blue-500, #3b82f6); border-color:var(--blue-500, #3b82f6); color:#fff; }

.wom-kpis { display:grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap:12px; margin-top:14px; }
@media (max-width: 1100px) { .wom-kpis { grid-template-columns: repeat(3, minmax(0,1fr)); } }
@media (max-width: 640px) { .wom-kpis { grid-template-columns: repeat(2, minmax(0,1fr)); } }
.wom-kpi { display:flex; flex-direction:column; gap:2px; text-align:left; padding:12px 14px; border-radius:12px;
  border:1px solid var(--border-color); border-top:4px solid var(--gray-400, #9ca3af); background:var(--card-bg, #fff); color:var(--text-color); }
button.wom-kpi { cursor:pointer; }
button.wom-kpi:hover { box-shadow: 0 0 0 1px var(--border-color); filter: brightness(1.03); }
.wom-kpi .t { font-size:11.5px; font-weight:600; text-transform:uppercase; letter-spacing:.04em; color:var(--text-muted); }
.wom-kpi .v { font-size:24px; font-weight:700; font-variant-numeric: tabular-nums; line-height:1.2; }
.wom-kpi .n { font-size:12px; color:var(--text-muted); }
.k-pending { border-top-color: var(--blue-500, #3b82f6); }
.k-urgent { border-top-color: var(--red-500, #ef4444); }
.k-urgent .v { color: var(--red-500, #ef4444); }
.k-wait { border-top-color: var(--orange-500, #f97316); }
.k-wait .v { color: var(--orange-500, #f97316); }
.k-repair { border-top-color: var(--cyan-500, #06b6d4); }
.k-approval { border-top-color: var(--purple-500, #a855f7); }

.wom-grid { display:grid; grid-template-columns: 1.25fr 1fr; gap:14px; margin-top:14px; }
@media (max-width: 900px) { .wom-grid { grid-template-columns: 1fr; } }
.wom-card { border:1px solid var(--border-color); border-radius:14px; background:var(--card-bg, #fff); padding:14px 16px; min-width:0; }
.wom-wide { grid-column: 1 / -1; }
.wom-card-h { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:10px; }
.wom-title { font-weight:700; font-size:14px; }
.wom-sub { font-size:12.5px; color:var(--text-muted); margin-top:2px; }
.wom-link { font-size:12.5px; font-weight:600; color:var(--blue-500, #3b82f6); background:none; border:0; cursor:pointer; padding:2px 0; white-space:nowrap; }

.wom-list { display:flex; flex-direction:column; gap:6px; }
.wom-row { display:flex; align-items:center; gap:10px; padding:9px 10px; border-radius:10px; cursor:pointer;
  border:1px solid var(--border-color); border-left:4px solid var(--blue-500, #3b82f6); background:var(--card-bg, #fff); }
.wom-row:hover { border-color: var(--blue-500, #3b82f6); }
.wom-row.Urgent { border-left-color:var(--orange-500, #f97316); }
.wom-row.Emergency { border-left-color:var(--red-500, #ef4444); }
.wom-row.wait { border-left-color:var(--gray-400, #9ca3af); }
.wom-row .id { font-weight:700; white-space:nowrap; }
.wom-row .m { flex:1; min-width:0; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.wom-row .d { color:var(--text-muted); }
.wom-pill, .wom-age { font-size:11px; font-weight:700; padding:2px 8px; border-radius:999px; white-space:nowrap; border:1px solid transparent; }
.wom-pill { color:var(--blue-500, #3b82f6); border-color: color-mix(in srgb, var(--blue-500, #3b82f6) 40%, transparent); }
.wom-pill.Urgent { color:var(--orange-500, #f97316); border-color: color-mix(in srgb, var(--orange-500, #f97316) 40%, transparent); }
.wom-pill.Emergency { color:var(--red-500, #ef4444); border-color: color-mix(in srgb, var(--red-500, #ef4444) 40%, transparent); }
.wom-pill.st { color:var(--text-muted); border-color: var(--border-color); }
.wom-age { color:var(--text-muted); border-color: var(--border-color); }
.wom-age.a2 { color:var(--orange-500, #f97316); border-color: color-mix(in srgb, var(--orange-500, #f97316) 45%, transparent); }
.wom-age.a3 { color:var(--red-500, #ef4444); border-color: color-mix(in srgb, var(--red-500, #ef4444) 45%, transparent); }
.wom-buckets { display:flex; gap:6px; flex-wrap:wrap; align-items:center; margin-top:6px; }
.wom-bucket { cursor:pointer; background:transparent; }
.wom-bucket:hover { border-color: var(--text-muted); }
.wom-bucket.on { color:#fff; background: var(--text-muted); border-color: var(--text-muted); }
.wom-bucket.a2.on { background: var(--orange-500, #f97316); border-color: var(--orange-500, #f97316); }
.wom-bucket.a3.on { background: var(--red-500, #ef4444); border-color: var(--red-500, #ef4444); }

.wom-legend { display:flex; gap:14px; font-size:12px; color:var(--text-muted); margin:-4px 0 10px; }
.wom-legend i { display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:5px; vertical-align:-1px; }
.lg-u, .seg-u { background: var(--red-500, #ef4444); }
.lg-p, .seg-p { background: var(--blue-500, #3b82f6); }
.lg-w, .seg-w { background: var(--orange-400, #fb923c); opacity:.75; }
.wom-bars { display:flex; flex-direction:column; gap:10px; }
.wom-bar { cursor:pointer; }
.wom-bar-top { display:flex; justify-content:space-between; gap:8px; margin-bottom:4px; }
.wom-bar-top .nm { font-weight:600; }
.wom-bar-top .nums { color:var(--text-muted); font-size:12px; white-space:nowrap; }
.wom-bar-top .nums b { color:var(--text-color); font-variant-numeric: tabular-nums; }
.wom-track { display:flex; height:8px; border-radius:999px; overflow:hidden; background: color-mix(in srgb, var(--text-muted) 18%, transparent); }
.wom-track span { height:100%; }
.wom-empty { padding:18px 6px; text-align:center; color:var(--text-muted); }
.wom-select { font:inherit; font-size:12.5px; padding:5px 8px; border-radius:8px; border:1px solid var(--border-color);
  background:var(--card-bg, #fff); color:var(--text-color); max-width:200px; }
.wom-snap-stats { display:grid; grid-template-columns: repeat(3, minmax(0,1fr)); gap:10px; }
.wom-stat { text-align:left; padding:10px 12px; border-radius:10px; border:1px solid var(--border-color); background:transparent; color:var(--text-color); cursor:pointer; }
.wom-stat:hover { border-color: var(--text-muted); }
.wom-stat .v { display:block; font-size:22px; font-weight:700; line-height:1.15; font-variant-numeric: tabular-nums; }
.wom-stat .t { font-size:12px; color:var(--text-muted); }
.wom-stat.s-u .v { color: var(--red-500, #ef4444); }
.wom-stat.s-w .v { color: var(--orange-500, #f97316); }
.wom-h { font-size:11.5px; font-weight:700; text-transform:uppercase; letter-spacing:.05em; color:var(--text-muted); margin:14px 0 6px; }
.wom-stack { display:flex; height:12px; border-radius:999px; overflow:hidden; background: color-mix(in srgb, var(--text-muted) 18%, transparent); }
.wom-stack span { height:100%; cursor:pointer; }
.wom-keys { display:flex; flex-wrap:wrap; gap:6px 14px; margin-top:8px; }
.wom-key { font-size:12px; color:var(--text-muted); background:none; border:0; padding:0; cursor:pointer; }
.wom-key:hover { color: var(--text-color); }
.wom-key i { display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:5px; vertical-align:-1px; }
.wom-key b { color: var(--text-color); font-variant-numeric: tabular-nums; }
.c-ns { background: var(--gray-400, #9ca3af); }
.c-ip { background: var(--blue-500, #3b82f6); }
.c-rw { background: var(--red-500, #ef4444); }
.c-pa { background: var(--orange-400, #fb923c); }
.wom-aging { display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap:8px; }
.wom-ag { padding:8px 10px; border-radius:10px; border:1px solid var(--border-color); background:transparent; color:var(--text-color); cursor:pointer; text-align:left; }
.wom-ag:hover { border-color: var(--text-muted); }
.wom-ag b { display:block; font-size:18px; font-variant-numeric: tabular-nums; }
.wom-ag span { font-size:11.5px; color:var(--text-muted); }
.wom-ag.g3 b { color: var(--orange-500, #f97316); }
.wom-ag.g4 b { color: var(--red-500, #ef4444); }
.wom-ag.g4 { border-color: color-mix(in srgb, var(--red-500, #ef4444) 40%, var(--border-color)); }

.wom-ok { color:var(--green-500, #22c55e); font-weight:600; }
"""

BLOCK_JS = """
const el = root_element;
const $ = (s) => el.querySelector(s);
const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
const SLIP = "Work Order Slip";
const NOT_PENDING = ["Completed", "Pending Approval"];
const short = (d) => (d || "").replace(/ - [^-]+$/, "");
const dur = (h) => {
  if (h == null || isNaN(h)) return "–";
  const m = Math.max(0, Math.round(h * 60)), d = Math.floor(m / 1440), hh = Math.floor((m % 1440) / 60), mm = m % 60;
  return d ? d + "d " + hh + "h" : hh ? hh + "h " + mm + "m" : mm + " min";
};
const go_list = (opts) => { frappe.route_options = Object.assign({ docstatus: 1 }, opts); frappe.set_route("List", SLIP); };

// Hero
const hr = new Date().getHours();
const greet = hr < 12 ? __("Good morning") : hr < 17 ? __("Good afternoon") : __("Good evening");
$(".wom-hello").textContent = greet + ", " + (frappe.session.user_fullname || "");
$(".wom-date").textContent = moment().format("dddd, DD MMM YYYY");
el.querySelectorAll("[data-new]").forEach((b) => b.addEventListener("click", () => frappe.new_doc(b.dataset.new)));

// KPI tiles
el.querySelector('[data-go="pending"]').addEventListener("click", () => go_list({ work_status: ["not in", NOT_PENDING] }));
el.querySelector('[data-go="urgent"]').addEventListener("click", () => go_list({ work_status: ["not in", NOT_PENDING], priority: ["in", ["Urgent", "Emergency"]] }));
el.querySelector('[data-go="awaiting"]').addEventListener("click", () => go_list({ work_status: "Pending Approval" }));
const setk = (k, v) => { const n = el.querySelector('[data-k="' + k + '"]'); if (n) n.textContent = v; };
frappe.xcall("work_order_management.dept_alerts.get_kpis").then((k) => {
  setk("pending", k.pending); setk("urgent", k.urgent); setk("awaiting", k.awaiting);
  setk("avg_repair", k.approved ? dur(k.avg_repair) : "–");
  setk("avg_wait", k.approved ? dur(k.avg_wait) : "–");
  setk("avg_note", k.approved ? __("Last 30 days · {0} approved", [k.approved]) : __("No approved work in 30 days"));
  if (k.oldest_wait != null) setk("awaiting_note", __("Oldest waiting {0}", [dur(k.oldest_wait)]));
}).catch(() => {});

// Department snapshot: status breakdown, aging, needs attention. Selector lets managers switch department.
const row_html = (p, extra) => `
  <div class="wom-row ${esc(p.priority)}" data-name="${esc(p.name)}">
    <span class="id">${esc(p.name)}</span>
    <span class="m">${esc(p.machine_name || "")}${extra || ""}</span>
    <span class="wom-pill st">${esc(__(p.work_status || "Not Started"))}</span>
    <span class="wom-pill ${esc(p.priority)}">${esc(__(p.priority || "Normal"))}</span>
    <span class="wom-age">${esc(dur(p.age_hours))}</span>
  </div>`;
const bind_rows = (box) => box.querySelectorAll(".wom-row").forEach((r) => r.addEventListener("click", () => frappe.set_route("Form", SLIP, r.dataset.name)));
const STATUS = [
  { key: "Not Started", cls: "c-ns" },
  { key: "In Progress", cls: "c-ip" },
  { key: "Rework Required", cls: "c-rw" },
  { key: "Pending Approval", cls: "c-pa", label: "Awaiting Approval" },
];
const AGES = [
  { key: "lt1", label: "< 1 day", from: 0, to: 1, cls: "g1" },
  { key: "d1_3", label: "1–3 days", from: 1, to: 3, cls: "g2" },
  { key: "d3_7", label: "3–7 days", from: 3, to: 7, cls: "g3" },
  { key: "gt7", label: "7+ days", from: 7, to: null, cls: "g4" },
];
let snap = null;
const dept_filter = () => (snap && snap.departments.length ? { assigned_department: ["in", snap.departments] } : {});

function render_snapshot() {
  const s = snap;
  const body = $(".wom-snap-body");
  $(".wom-snap-title").textContent = s.scope === "mine" ? __("My department") : __("Department view");
  $(".wom-snap-sub").innerHTML = esc(s.label) + " · " +
    (s.pending ? __("{0} pending", [s.pending]) : '<span class="wom-ok">' + __("All clear") + "</span>") +
    (s.awaiting ? " · " + __("{0} awaiting approval", [s.awaiting]) : "");

  const total = Object.values(s.status).reduce((a, b) => a + b, 0);
  const w = (n) => (total ? (n / total) * 100 : 0) + "%";

  body.innerHTML = `
    <div class="wom-snap-stats">
      <button class="wom-stat" data-f="pending"><span class="v">${s.pending}</span><span class="t">${__("Pending work")}</span></button>
      <button class="wom-stat s-u" data-f="urgent"><span class="v">${s.urgent}</span><span class="t">${__("Urgent / Emergency")}</span></button>
      <button class="wom-stat s-w" data-f="awaiting"><span class="v">${s.awaiting}</span><span class="t">${s.oldest_wait != null ? __("Awaiting · oldest {0}", [dur(s.oldest_wait)]) : __("Awaiting approval")}</span></button>
    </div>

    <div class="wom-h">${__("Status")}</div>
    <div class="wom-stack">${STATUS.map((x) => `<span class="${x.cls}" data-st="${esc(x.key)}" title="${esc(__(x.label || x.key))}: ${s.status[x.key] || 0}" style="width:${w(s.status[x.key] || 0)}"></span>`).join("")}</div>
    <div class="wom-keys">${STATUS.map((x) => `<button class="wom-key" data-st="${esc(x.key)}"><i class="${x.cls}"></i>${esc(__(x.label || x.key))} <b>${s.status[x.key] || 0}</b></button>`).join("")}</div>

    <div class="wom-h">${__("Age of pending work (since slip raised)")}</div>
    <div class="wom-aging">${AGES.map((a) => `<button class="wom-ag ${a.cls}" data-age="${a.key}"><b>${s.ages[a.key] || 0}</b><span>${a.label}</span></button>`).join("")}</div>

    <div class="wom-h">${__("Needs attention first")}</div>
    <div class="wom-list wom-attn">${s.attention.length
      ? s.attention.map((p) => row_html(p, s.scope !== "mine" && !(s.departments.length === 1) ? ' <span class="d">· ' + esc(short(p.assigned_department)) + "</span>" : "")).join("")
      : '<div class="wom-empty wom-ok">&#10003; ' + __("Nothing pending.") + "</div>"}</div>`;

  body.querySelectorAll("[data-f]").forEach((b) => b.addEventListener("click", () => {
    const f = b.dataset.f;
    if (f === "awaiting") return go_list(Object.assign({ work_status: "Pending Approval" }, dept_filter()));
    const base = Object.assign({ work_status: ["not in", NOT_PENDING] }, dept_filter());
    if (f === "urgent") base.priority = ["in", ["Urgent", "Emergency"]];
    go_list(base);
  }));
  body.querySelectorAll("[data-st]").forEach((b) => b.addEventListener("click", () =>
    go_list(Object.assign({ work_status: b.dataset.st }, dept_filter()))));
  body.querySelectorAll("[data-age]").forEach((b) => b.addEventListener("click", () => {
    const a = AGES.find((x) => x.key === b.dataset.age);
    const fmt = (days) => moment().subtract(days, "days").format("YYYY-MM-DD HH:mm:ss");
    const creation = a.to == null ? ["<", fmt(a.from)] : ["between", [fmt(a.to), fmt(a.from)]];
    go_list(Object.assign({ work_status: ["not in", NOT_PENDING], creation }, dept_filter()));
  }));
  bind_rows(body);
}

function load_snapshot(dept) {
  $(".wom-snap-body").innerHTML = '<div class="wom-empty">' + __("Loading…") + "</div>";
  frappe.xcall("work_order_management.dept_alerts.get_department_snapshot", { department: dept || null })
    .then((r) => { snap = r; render_snapshot(); })
    .catch(() => { $(".wom-snap-body").innerHTML = '<div class="wom-empty">' + __("Could not load.") + "</div>"; });
}

const sel = $(".wom-select");
sel.addEventListener("change", () => load_snapshot(sel.value));
load_snapshot(null);

// By department: stacked bar = urgent + other pending + awaiting approval
frappe.xcall("work_order_management.dept_alerts.get_department_overview").then((r) => {
  const list = r.departments || [];
  sel.innerHTML = '<option value="">' + __("My department") + '</option><option value="__all__">' + __("All departments") + "</option>" +
    list.map((d) => `<option value="${esc(d.department)}">${esc(d.label)}</option>`).join("");
  $(".wom-total").textContent = __("{0} pending", [r.total || 0]) + " · " + __("{0} awaiting approval", [r.awaiting || 0]);
  const box = $(".wom-bars");
  if (!list.length) { box.innerHTML = '<div class="wom-empty wom-ok">&#10003; ' + __("No open work orders.") + "</div>"; return; }
  const max = Math.max(1, ...list.map((d) => d.total + d.awaiting));
  const w = (n) => (n ? Math.max(3, (n / max) * 100) : 0) + "%";
  box.innerHTML = list.slice(0, 8).map((d) => `
    <div class="wom-bar" data-dept="${esc(d.department)}">
      <div class="wom-bar-top"><span class="nm">${esc(d.label)}</span>
        <span class="nums"><b>${d.total}</b> ${__("pending")}${d.urgent ? ' (<b style="color:var(--red-500)">' + d.urgent + "</b> " + __("urgent") + ")" : ""} · <b>${d.awaiting}</b> ${__("awaiting")}</span></div>
      <div class="wom-track"><span class="seg-u" style="width:${w(d.urgent)}"></span><span class="seg-p" style="width:${w(d.total - d.urgent)}"></span><span class="seg-w" style="width:${w(d.awaiting)}"></span></div>
    </div>`).join("");
  box.querySelectorAll(".wom-bar").forEach((b) => b.addEventListener("click", () =>
    go_list({ assigned_department: b.dataset.dept, work_status: ["!=", "Completed"] })));
}).catch(() => { $(".wom-bars").innerHTML = '<div class="wom-empty">' + __("Could not load.") + "</div>"; });

// Waiting for approval, oldest first. Bucket chips (0-4h / 4-24h / 24h+) filter the list.
const H = (x) => x.waiting_hours || 0;
const BUCKETS = [
  { key: "b1", label: "0–4 h", cls: "", test: (x) => H(x) < 4 },
  { key: "b2", label: "4–24 h", cls: "a2", test: (x) => H(x) >= 4 && H(x) < 24 },
  { key: "b3", label: "24 h+", cls: "a3", test: (x) => H(x) >= 24 },
];
let wait_rows = [];
let wait_bucket = null;

$("[data-awaiting]").addEventListener("click", () => {
  const b = BUCKETS.find((x) => x.key === wait_bucket);
  const names = b ? wait_rows.filter(b.test).map((x) => x.name) : null;
  go_list(names && names.length ? { name: ["in", names] } : { work_status: "Pending Approval" });
});

function render_wait() {
  const box = $(".wom-wait");
  const b = BUCKETS.find((x) => x.key === wait_bucket);
  const rows = b ? wait_rows.filter(b.test) : wait_rows;
  const limit = b ? 50 : 8;

  el.querySelectorAll(".wom-bucket").forEach((c) => c.classList.toggle("on", c.dataset.b === wait_bucket));
  $("[data-awaiting]").textContent = b ? __("Open these in list") : __("View all");

  if (!wait_rows.length) { box.innerHTML = '<div class="wom-empty wom-ok">&#10003; ' + __("All finished work is approved.") + "</div>"; return; }
  if (!rows.length) { box.innerHTML = '<div class="wom-empty">' + __("Nothing waiting {0}.", [b.label]) + "</div>"; return; }
  box.innerHTML = rows.slice(0, limit).map((p) => {
    const cls = H(p) >= 24 ? "a3" : H(p) >= 4 ? "a2" : "";
    return `
    <div class="wom-row wait" data-name="${esc(p.name)}">
      <span class="id">${esc(p.name)}</span>
      <span class="m">${esc(p.machine_name || "")} <span class="d">· ${esc(__("done by {0}", [short(p.assigned_department)]))}</span></span>
      <span class="wom-pill ${esc(p.priority)}">${esc(__(p.priority || "Normal"))}</span>
      <span class="wom-age ${cls}">${esc(__("waiting {0}", [dur(p.waiting_hours)]))}</span>
    </div>`;
  }).join("") + (rows.length > limit ? '<div class="wom-sub" style="text-align:center">+' + (rows.length - limit) + " " + __("more") + "</div>" : "");
  bind_rows(box);
}

frappe.xcall("work_order_management.dept_alerts.get_awaiting_approval").then((r) => {
  wait_rows = r.rows || [];
  if (!wait_rows.length) {
    $(".wom-wait-sub").innerHTML = '<span class="wom-ok">' + __("Nothing waiting for approval.") + "</span>";
    return render_wait();
  }
  $(".wom-wait-sub").innerHTML =
    __("{0} work orders are done and waiting for the approver. This time is not counted against the departments.", [wait_rows.length]) +
    '<div class="wom-buckets">' +
    BUCKETS.map((bk) => `<button class="wom-age wom-bucket ${bk.cls}" data-b="${bk.key}" title="${esc(__("Show only {0}", [bk.label]))}">${wait_rows.filter(bk.test).length} · ${bk.label}</button>`).join("") +
    '<button class="wom-link wom-bucket-clear" style="display:none">' + __("Show all") + "</button></div>";
  el.querySelectorAll(".wom-bucket").forEach((c) => c.addEventListener("click", () => {
    wait_bucket = wait_bucket === c.dataset.b ? null : c.dataset.b;
    el.querySelector(".wom-bucket-clear").style.display = wait_bucket ? "" : "none";
    render_wait();
  }));
  el.querySelector(".wom-bucket-clear").addEventListener("click", () => {
    wait_bucket = null;
    el.querySelector(".wom-bucket-clear").style.display = "none";
    render_wait();
  });
  render_wait();
}).catch(() => { $(".wom-wait").innerHTML = '<div class="wom-empty">' + __("Could not load.") + "</div>"; });
"""


def _upsert(doctype, name, values):
    if frappe.db.exists(doctype, name):
        doc = frappe.get_doc(doctype, name)
        doc.update(values)
        doc.save(ignore_permissions=True)
    else:
        doc = frappe.new_doc(doctype)
        doc.update(values)
        doc.name = name
        doc.set("__newname", name)
        doc.insert(ignore_permissions=True)
    return doc.name


def _hid():
    return frappe.generate_hash(length=10)


def build():
    # ---- Number cards
    card_names = []
    for label, color, filters in NUMBER_CARDS:
        card_names.append(
            _upsert(
                "Number Card",
                label,
                {
                    "label": label,
                    "type": "Document Type",
                    "document_type": SLIP,
                    "function": "Count",
                    "filters_json": filters,
                    "color": color,
                    "is_public": 1,
                    "show_percentage_stats": 0,
                    "is_standard": 0,
                    "module": MODULE,
                },
            )
        )

    # ---- Charts
    chart_names = []
    for c in CHARTS:
        values = {
            "document_type": SLIP,
            "is_public": 1,
            "is_standard": 0,
            "module": MODULE,
            "timeseries": 0,
            "filters_json": "[]",
        }
        values.update(c)
        chart_names.append(_upsert("Dashboard Chart", c["chart_name"], values))

    # ---- Custom HTML block
    block = _upsert(
        "Custom HTML Block",
        BLOCK,
        {"html": BLOCK_HTML, "style": BLOCK_CSS, "script": BLOCK_JS, "private": 0},
    )

    # ---- Workspace
    ws = frappe.get_doc("Workspace", WS)

    have = {s.label for s in ws.shortcuts}
    for s in EXTRA_SHORTCUTS:
        if s["label"] not in have and frappe.db.exists("DocType", s["link_to"]):
            ws.append("shortcuts", s)

    ws.set("number_cards", [{"number_card_name": n, "label": CARD_LABELS.get(n, n)} for n in card_names])
    ws.set("charts", [{"chart_name": n, "label": CHART_LABELS.get(n, n)} for n in chart_names])
    ws.set("custom_blocks", [{"custom_block_name": block, "label": BLOCK}])

    def header(text):
        return {"id": _hid(), "type": "header", "data": {"text": f'<span class="h4"><b>{text}</b></span>', "col": 12}}

    content = [
        {"id": _hid(), "type": "custom_block", "data": {"custom_block_name": block, "col": 12}},
        header("Overview"),
    ]
    # Workspace content refers to the child-row LABEL (not the Number Card / Chart document name)
    content += [{"id": _hid(), "type": "number_card", "data": {"number_card_name": CARD_LABELS.get(n, n), "col": 4}}
                for n in card_names]
    content.append(header("Quick Actions"))
    content += [{"id": _hid(), "type": "shortcut", "data": {"shortcut_name": s.label, "col": 3}} for s in ws.shortcuts]
    content.append(header("Analytics"))
    content += [{"id": _hid(), "type": "chart", "data": {"chart_name": CHART_LABELS.get(n, n), "col": 12}}
                for n in chart_names]
    cards = [l.label for l in ws.links if l.type == "Card Break"]
    if cards:
        content.append(header("Reports &amp; Masters"))
        content += [{"id": _hid(), "type": "card", "data": {"card_name": c, "col": 4}} for c in cards]

    ws.content = json.dumps(content)
    ws.save(ignore_permissions=True)
    frappe.db.commit()
    frappe.clear_cache()
    print(f"Workspace '{WS}' updated: {len(card_names)} cards, {len(chart_names)} charts, "
          f"{len(ws.shortcuts)} shortcuts, {len(cards)} link cards.")