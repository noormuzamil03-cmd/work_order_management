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
    ("WOS Completed This Month", "Green", _filters(("work_status", "=", "Completed"), ("date", "Timespan", "this month"))),
    ("WOS Raised Today", "Cyan", _filters(("date", "Timespan", "today"))),
    ("WOS Awaiting Approval", "Grey", _filters(SUBMITTED, ("work_status", "=", "Pending Approval"))),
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
        "chart_name": "WOS by Status",
        "chart_type": "Group By",
        "type": "Donut",
        "group_by_type": "Count",
        "group_by_based_on": "work_status",
        "filters_json": _filters(SUBMITTED),
    },
    {
        "chart_name": "WOS Open by Department",
        "chart_type": "Group By",
        "type": "Bar",
        "group_by_type": "Count",
        "group_by_based_on": "assigned_department",
        "number_of_groups": 10,
        "filters_json": _filters(SUBMITTED, OPEN),
    },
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
    {
        "chart_name": "WOS Open by Priority",
        "chart_type": "Group By",
        "type": "Pie",
        "group_by_type": "Count",
        "group_by_based_on": "priority",
        "filters_json": _filters(SUBMITTED, OPEN),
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
    <section class="wom-card">
      <div class="wom-card-h">
        <div><div class="wom-title wom-mine-title">My department</div><div class="wom-sub wom-mydept">Loading…</div></div>
        <button class="wom-link" data-mine>View all</button>
      </div>
      <div class="wom-list wom-mine"><div class="wom-empty">Loading…</div></div>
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

// My department (or, for users without a department, the oldest pending work)
const row_html = (p, extra) => `
  <div class="wom-row ${esc(p.priority)}" data-name="${esc(p.name)}">
    <span class="id">${esc(p.name)}</span>
    <span class="m">${esc(p.machine_name || "")}${extra || ""}</span>
    <span class="wom-pill st">${esc(__(p.work_status || "Not Started"))}</span>
    <span class="wom-pill ${esc(p.priority)}">${esc(__(p.priority || "Normal"))}</span>
    <span class="wom-age">${esc(frappe.datetime.prettyDate(p.creation))}</span>
  </div>`;
const bind_rows = (box) => box.querySelectorAll(".wom-row").forEach((r) => r.addEventListener("click", () => frappe.set_route("Form", SLIP, r.dataset.name)));
const order = { Emergency: 0, Urgent: 1, Normal: 2 };
let mine_depts = [];
$("[data-mine]").addEventListener("click", () => go_list(mine_depts.length
  ? { assigned_department: ["in", mine_depts], work_status: ["not in", NOT_PENDING] }
  : { work_status: ["not in", NOT_PENDING] }));

frappe.xcall("work_order_management.dept_alerts.get_my_pending").then((r) => {
  mine_depts = r.departments || [];
  const box = $(".wom-mine");
  if (!mine_depts.length) {
    $(".wom-mine-title").textContent = __("Oldest pending work");
    return frappe.xcall("work_order_management.dept_alerts.get_oldest_pending").then((o) => {
      const rows = o.rows || [];
      $(".wom-mydept").textContent = rows.length ? __("All departments · oldest first") : "";
      if (!rows.length) { box.innerHTML = '<div class="wom-empty wom-ok">&#10003; ' + __("No pending work.") + "</div>"; return; }
      box.innerHTML = rows.map((p) => row_html(p, ' <span class="d">· ' + esc(short(p.assigned_department)) + "</span>")).join("");
      bind_rows(box);
    });
  }
  const rows = r.pending || [];
  const waiting = (r.awaiting || []).length;
  $(".wom-mydept").innerHTML = esc((r.labels || []).join(", ")) + " · " +
    (rows.length ? __("{0} pending", [rows.length]) : '<span class="wom-ok">' + __("All clear") + "</span>") +
    (waiting ? " · " + __("{0} awaiting approval", [waiting]) : "");
  if (!rows.length) { box.innerHTML = '<div class="wom-empty wom-ok">&#10003; ' + __("Nothing pending for your department.") + "</div>"; return; }
  rows.sort((a, b) => (order[a.priority] ?? 3) - (order[b.priority] ?? 3));
  box.innerHTML = rows.slice(0, 7).map((p) => row_html(p)).join("") +
    (rows.length > 7 ? '<div class="wom-sub" style="text-align:center">+' + (rows.length - 7) + " " + __("more") + "</div>" : "");
  bind_rows(box);
}).catch(() => { $(".wom-mine").innerHTML = '<div class="wom-empty">' + __("Could not load.") + "</div>"; });

// By department: stacked bar = urgent + other pending + awaiting approval
frappe.xcall("work_order_management.dept_alerts.get_department_overview").then((r) => {
  const list = r.departments || [];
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
    content += [{"id": _hid(), "type": "chart", "data": {"chart_name": CHART_LABELS.get(n, n), "col": 6}}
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