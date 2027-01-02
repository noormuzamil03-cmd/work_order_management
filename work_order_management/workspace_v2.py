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


COMPLETION = "Work Order Completion"


def _filters(*conds, doctype=SLIP):
    return json.dumps([[doctype, *c, False] for c in conds])


SUBMITTED = ("docstatus", "=", 1)
NOT_CANCELLED = ("docstatus", "!=", 2)

# Upar command center mein pending / urgent / awaiting pehle se hain, is liye yahan sirf
# woh numbers jo kahin aur nazar nahi aate: aaj aur is mahine kitna kaam aaya, kitna mukammal hua.
# (label, color, doctype, filters)
# Number cards / charts workspace par nahi: sab numbers upar command center mein hain.
NUMBER_CARDS = []
CARD_LABELS = {}
# Purane cards jo ab command center dikhata hai (duplicate) — build() inhein hata deta hai.
OLD_CARDS = ("WOS Not Started", "WOS In Progress", "WOS Urgent Open", "WOS Completed This Month",
             "WOS Awaiting Approval", "WOS Raised Today", "WOS Raised This Month",
             "WOC Approved Today", "WOC Approved This Month")
OLD_CHARTS = ("WOS by Status", "WOS Open by Department", "WOS Daily Trend", "WOS Open by Priority")
CHARTS = []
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
  <header class="wom-top">
    <div>
      <div class="wom-hello">Welcome</div>
      <div class="wom-date"></div>
    </div>
    <div class="wom-actions">
      <button class="wom-btn" data-new="Work Permit">Work Permit</button>
      <button class="wom-btn" data-new="HSE Register">HSE Register</button>
      <button class="wom-btn primary" data-new="Work Order Slip">+ New Work Order</button>
    </div>
  </header>

  <section class="wom-card wom-flow">
    <div class="wom-head">
      <div>
        <div class="wom-title">Work order flow</div>
        <div class="wom-sub">Every work order moves through these steps. Click a step to see its work orders.</div>
      </div>
      <div class="wom-head-r wom-flow-r"></div>
    </div>
    <ol class="wom-steps"><li class="wom-empty">Loading…</li></ol>
    <div class="wom-flow-back"><i class="dot r"></i>Not satisfied (requesting department) or Send Back (approver) returns the work to Repair.</div>
    <div class="wom-drafts"></div>
  </section>


  <section class="wom-card wom-board">
    <aside class="wom-depts">
      <div class="wom-cap">Assigned departments</div>
      <div class="wom-dlist"><div class="wom-empty">Loading…</div></div>
    </aside>
    <div class="wom-detail"><div class="wom-empty">Loading…</div></div>
  </section>

  <section class="wom-card wom-waitcard wom-confirmcard">
    <div class="wom-head">
      <div>
        <div class="wom-title">Waiting for confirmation</div>
        <div class="wom-sub wom-confirm-sub">Work is done. The requesting department checks it before it goes to the approver.</div>
      </div>
      <div class="wom-head-r"><button class="wom-link" data-confirming>Open in list →</button></div>
    </div>
    <div class="wom-confirm"><div class="wom-empty">Loading…</div></div>
  </section>

  <section class="wom-card wom-waitcard">
    <div class="wom-head">
      <div>
        <div class="wom-title">Waiting for approval</div>
        <div class="wom-sub wom-wait-sub">Work is done. This time is not counted against the department.</div>
      </div>
      <div class="wom-head-r">
        <div class="wom-seg"></div>
        <button class="wom-link" data-awaiting>Open in list →</button>
      </div>
    </div>
    <div class="wom-wait"><div class="wom-empty">Loading…</div></div>
  </section>

  <section class="wom-card wom-permits" style="display:none">
    <div class="wom-head">
      <div>
        <div class="wom-title">Work Permits</div>
        <div class="wom-sub">HSE Register &rarr; Production &rarr; Receiver &rarr; HSE close-out</div>
      </div>
      <div class="wom-head-r"><span class="wom-sub wom-permit-month"></span><button class="wom-link" data-plist>Open list →</button><button class="wom-btn primary" data-pws>Work Permits workspace →</button></div>
    </div>
    <div class="wom-pgrid"></div>
  </section>
</div>
"""

BLOCK_CSS = """
.wom { --line: var(--border-color); --soft: color-mix(in srgb, var(--text-color) 5%, transparent);
  --b: var(--blue-500, #3b82f6); --r: var(--red-500, #ef4444); --o: var(--orange-500, #f97316);
  --g: var(--gray-400, #9ca3af); --c: var(--cyan-500, #06b6d4); --p: var(--purple-500, #a855f7);
  --v: var(--purple-600, #7c3aed); --gr: var(--green-500, #22c55e);
  color: var(--text-color); font-size: 13px; line-height: 1.45; }
.wom * { box-sizing: border-box; }
.wom button { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; text-align: left; }

/* Header */
.wom-top { display:flex; flex-wrap:wrap; gap:12px; align-items:flex-end; justify-content:space-between; margin: 4px 0 16px; }
.wom-hello { font-size:20px; font-weight:600; letter-spacing:-.01em; }
.wom-date { color:var(--text-muted); margin-top:2px; }
.wom-actions { display:flex; gap:8px; flex-wrap:wrap; }
.wom .wom-btn { padding:7px 14px; border-radius:8px; border:1px solid var(--line); background:var(--card-bg, #fff); font-weight:500; }
.wom .wom-btn:hover { background: var(--soft); }
.wom .wom-btn.primary { background:var(--b); border-color:var(--b); color:#fff; }
.wom .wom-btn.primary:hover { filter:brightness(1.07); }

.dot { display:inline-block; width:8px; height:8px; border-radius:50%; flex:none; }
.dot.b { background:var(--b); } .dot.r { background:var(--r); } .dot.o { background:var(--o); }
.dot.c { background:var(--c); } .dot.p { background:var(--p); } .dot.g { background:var(--g); }
.dot.v { background:var(--v); } .dot.gr { background:var(--gr); }

/* Flow: the steps every work order passes */
.wom-flow { padding:18px 22px 14px; margin:0 0 16px; }
.wom-steps { list-style:none; margin:14px 0 0; padding:0; display:grid; grid-template-columns:repeat(5, minmax(0,1fr)); gap:0; }
.wom-steps > li { position:relative; min-width:0; }
.wom-steps > li + li::before { content:""; position:absolute; left:-9px; top:22px; width:10px; height:10px;
  border-top:2px solid var(--line); border-right:2px solid var(--line); transform:rotate(45deg); }
.wom .wom-step { display:flex; flex-direction:column; gap:3px; width:calc(100% - 16px); height:100%; margin:0 8px; padding:12px 14px 10px;
  border:1px solid var(--line); border-top:3px solid var(--sc, var(--g)); border-radius:10px; }
.wom .wom-step:hover { background:var(--soft); }
.wom-step .sn { display:flex; align-items:center; gap:8px; font-size:12px; color:var(--text-muted); }
.wom-step .sn i { font-style:normal; display:inline-flex; align-items:center; justify-content:center; width:20px; height:20px;
  border-radius:50%; background:color-mix(in srgb, var(--sc, var(--g)) 15%, transparent); color:var(--sc, var(--g)); font-weight:600; font-size:11px; }
.wom-step .st { font-weight:600; font-size:13.5px; }
.wom-step .sv { font-size:28px; font-weight:600; letter-spacing:-.02em; font-variant-numeric:tabular-nums; line-height:1.15; margin-top:2px; }
.wom-step .sv small { font-size:12px; font-weight:400; color:var(--text-muted); letter-spacing:0; margin-left:4px; }
.wom-step .sm { display:flex; justify-content:space-between; align-items:baseline; gap:8px; margin-top:auto; padding-top:9px;
  border-top:1px dashed var(--line); font-size:12px; color:var(--text-muted); }
.wom-step .sm b { color:var(--text-color); font-weight:600; font-size:13px; font-variant-numeric:tabular-nums; white-space:nowrap; }
.wom-step .sw { margin-bottom:8px; }
.wom-step.zero .sv { color:var(--text-muted); font-weight:400; }
.wom-step .sw { font-size:12px; color:var(--text-muted); }
.wom-step .sw b { color:var(--text-color); font-weight:600; }
.wom-step.new .st::after { content:"New step"; margin-left:8px; padding:1px 7px; border-radius:999px; font-size:10.5px; font-weight:600;
  background:color-mix(in srgb, var(--v) 14%, transparent); color:var(--v); vertical-align:1px; }
.wom .wom-alert { display:inline-flex; align-items:center; gap:8px; padding:6px 12px; border-radius:999px; font-weight:600;
  background:color-mix(in srgb, var(--r) 10%, transparent); color:var(--r); }
.wom .wom-alert:hover { background:color-mix(in srgb, var(--r) 16%, transparent); }
.wom-alert.ok { background:color-mix(in srgb, var(--gr) 12%, transparent); color:var(--green-700, #15803d); cursor:default; }
.wom-flow-back { display:flex; align-items:center; gap:8px; margin:12px 8px 0; font-size:12px; color:var(--text-muted); }
.wom-drafts:empty { display:none; }
.wom-drafts { margin:6px 8px 0; font-size:12px; color:var(--text-muted); }
.wom-drafts button { background:none; border:0; padding:0; color:var(--o); font-weight:600; cursor:pointer; }
@media (max-width: 1000px) { .wom-steps { grid-template-columns:repeat(2, minmax(0,1fr)); gap:10px 0; }
  .wom-steps > li + li::before { display:none; } }

/* Waiting for confirmation */
.wom-confirm { margin-top:12px; }
.wom-tbl .you { display:inline-block; margin-left:8px; padding:1px 8px; border-radius:999px; font-size:11px; font-weight:600;
  background:color-mix(in srgb, var(--v) 14%, transparent); color:var(--v); }
.wom-tbl tr.mine td:first-child { box-shadow: inset 3px 0 0 var(--v); }

/* Cards */
.wom-card { margin-top:16px; border:1px solid var(--line); border-radius:12px; background:var(--card-bg, #fff); }
.wom-title { font-size:15px; font-weight:600; }
.wom-sub { color:var(--text-muted); margin-top:2px; }
.wom-cap { font-size:11px; font-weight:600; letter-spacing:.06em; text-transform:uppercase; color:var(--text-muted); }
.wom .wom-link { color:var(--b); font-weight:500; white-space:nowrap; }
.wom .wom-link:hover { text-decoration:underline; }
.wom-empty { padding:28px 8px; text-align:center; color:var(--text-muted); }
.wom-ok { color: var(--green-600, #16a34a); }

/* Board: department list (left) + detail (right) */
.wom-board { display:grid; grid-template-columns: 270px minmax(0,1fr); }
@media (max-width: 900px) { .wom-board { grid-template-columns: 1fr; } .wom-depts { border-right:0 !important; border-bottom:1px solid var(--line); } }
.wom-depts { padding:16px 10px 12px; border-right:1px solid var(--line); }
.wom-depts .wom-cap { padding:0 8px 8px; }
.wom-dlist { display:flex; flex-direction:column; gap:2px; max-height:440px; overflow:auto; }
.wom .wom-d { display:block; width:100%; padding:8px 10px; border-radius:8px; }
.wom .wom-d:hover { background:var(--soft); }
.wom .wom-d.on { background: color-mix(in srgb, var(--b) 12%, transparent); }
.wom-d .r1 { display:flex; justify-content:space-between; gap:8px; align-items:baseline; }
.wom-d .nm { font-weight:500; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.wom-d.on .nm { color:var(--b); font-weight:600; }
.wom-d .ct { font-variant-numeric:tabular-nums; font-weight:600; }
.wom-d .ct small { font-weight:400; color:var(--text-muted); }
.wom-d .trk { display:flex; height:4px; margin-top:6px; border-radius:4px; overflow:hidden; background:var(--soft); }
.wom-d .trk span { height:100%; }
.wom-d .sep { height:1px; background:var(--line); margin:6px 8px; }
.wom-dsep { height:1px; background:var(--line); margin:6px 8px; }

.wom-detail { padding:18px 22px 10px; min-width:0; }
.wom-head { display:flex; justify-content:space-between; align-items:flex-start; gap:12px; flex-wrap:wrap; }
.wom-head-r { display:flex; align-items:center; gap:14px; flex-wrap:wrap; }
.wom-chips { display:flex; gap:18px; flex-wrap:wrap; margin-top:8px; }
.wom .wom-chip { display:flex; align-items:baseline; gap:6px; }
.wom-chip b { font-size:18px; font-weight:600; font-variant-numeric:tabular-nums; }
.wom-chip span { color:var(--text-muted); }
.wom .wom-chip:hover span { color:var(--text-color); }
.wom-chip.r b { color:var(--r); } .wom-chip.o b { color:var(--o); } .wom-chip.v b { color:var(--v); }
.wom-chip.zero b { color:var(--text-muted); }

.wom-block { margin-top:20px; }
.wom-block .wom-cap { margin-bottom:8px; }
.wom-stack { display:flex; height:8px; border-radius:8px; overflow:hidden; background:var(--soft); gap:2px; }
.wom-stack span { height:100%; cursor:pointer; }
.wom-keys { display:flex; flex-wrap:wrap; gap:6px 18px; margin-top:10px; }
.wom .wom-key { display:flex; align-items:center; gap:6px; color:var(--text-muted); }
.wom .wom-key:hover { color:var(--text-color); }
.wom-key b { color:var(--text-color); font-weight:600; font-variant-numeric:tabular-nums; }
.wom-key.zero b { color:var(--text-muted); font-weight:400; }
.bg-ns { background:var(--g); } .bg-ip { background:var(--b); } .bg-rw { background:var(--r); } .bg-pa { background:var(--o); }
.bg-pc { background:var(--v); }

.wom-ages { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); border:1px solid var(--line); border-radius:10px; overflow:hidden; }
.wom .wom-age { padding:10px 14px; border-left:1px solid var(--line); }
.wom .wom-age:first-child { border-left:0; }
.wom .wom-age:hover { background:var(--soft); }
.wom-age b { display:block; font-size:18px; font-weight:600; font-variant-numeric:tabular-nums; }
.wom-age span { font-size:12px; color:var(--text-muted); }
.wom-age.warn b { color:var(--o); } .wom-age.bad b { color:var(--r); }
.wom-age.zero b { color:var(--text-muted); font-weight:400; }

/* Tables */
.wom-tbl { width:100%; border-collapse:collapse; font-size:13px; color:var(--text-color); margin:0; background:transparent; }
.wom-tbl th { font-size:11px; font-weight:600; letter-spacing:.05em; text-transform:uppercase; color:var(--text-muted);
  text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); white-space:nowrap; }
.wom-tbl td { color:var(--text-color); background:transparent; padding:10px; border-bottom:1px solid var(--line); vertical-align:middle; }
.wom-tbl tr:last-child td { border-bottom:0; }
.wom-tbl tbody tr { cursor:pointer; }
.wom-tbl tbody tr:hover td { background:var(--soft); }
.wom-tbl .id { font-weight:600; white-space:nowrap; }
.wom-tbl .mc { max-width:260px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.wom-tbl .mu { color:var(--text-muted); white-space:nowrap; }
.wom-tbl .num { text-align:right; white-space:nowrap; font-variant-numeric:tabular-nums; }
.wom-pr { display:inline-flex; align-items:center; gap:6px; white-space:nowrap; }
.wom-pr.Emergency { color:var(--r); font-weight:600; } .wom-pr.Urgent { color:var(--o); font-weight:600; }
.wom-tbl td.t-warn { color:var(--o); font-weight:600; } .wom-tbl td.t-bad { color:var(--r); font-weight:600; }

.wom-waitcard { padding:18px 22px 10px; }
.wom-seg { display:inline-flex; border:1px solid var(--line); border-radius:8px; overflow:hidden; }
.wom .wom-seg button { padding:5px 12px; font-size:12.5px; color:var(--text-muted); border-left:1px solid var(--line); white-space:nowrap; }
.wom .wom-seg button:first-child { border-left:0; }
.wom .wom-seg button:hover { color:var(--text-color); }
.wom .wom-seg button.on { background: color-mix(in srgb, var(--b) 12%, transparent); color:var(--b); font-weight:600; }
.wom-wait { margin-top:12px; }
.wom-more { text-align:center; color:var(--text-muted); padding:10px; }
.wom-permits { padding:18px 22px 18px; }
.wom-pgrid { display:grid; grid-template-columns:repeat(6, minmax(0,1fr)); border:1px solid var(--line); border-radius:10px; overflow:hidden; margin-top:12px; }
.wom .wom-pt { padding:12px 14px; border-left:1px solid var(--line); }
.wom .wom-pt:first-child { border-left:0; }
.wom .wom-pt:hover { background:var(--soft); }
.wom-pt b { display:block; font-size:22px; font-weight:600; font-variant-numeric:tabular-nums; }
.wom-pt span { font-size:12px; color:var(--text-muted); }
.wom-pt small { display:block; font-size:11px; color:var(--text-muted); margin-top:2px; }
.wom-pt.zero b { color:var(--text-muted); font-weight:400; }
.wom-pt.bad b { color:var(--r); } .wom-pt.warn b { color:var(--o); }
@media (max-width: 1000px) { .wom-pgrid { grid-template-columns:repeat(3, minmax(0,1fr)); } .wom .wom-pt { border-left:0; border-top:1px solid var(--line); } }
"""

BLOCK_JS = """
const el = root_element;
const $ = (s) => el.querySelector(s);
const $$ = (s, box) => (box || el).querySelectorAll(s);
const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
const SLIP = "Work Order Slip";
const NOT_PENDING = ["Completed", "Pending Approval", "Pending Confirmation"];
const CONFIRMING = "Pending Confirmation";
const COMPLETION = "Work Order Completion";
const API = "work_order_management.dept_alerts.";
const short = (d) => (d || "").replace(/ - [^-]+$/, "");
const dur = (h) => {
  if (h == null || isNaN(h)) return "–";
  const m = Math.max(0, Math.round(h * 60)), d = Math.floor(m / 1440), hh = Math.floor((m % 1440) / 60), mm = m % 60;
  return d ? d + "d " + hh + "h" : hh ? hh + "h " + mm + "m" : mm + " min";
};
const go_list = (opts) => { frappe.route_options = Object.assign({ docstatus: 1 }, opts); frappe.set_route("List", SLIP); };
const open_slip = (name) => frappe.set_route("Form", SLIP, name);
const empty = (msg, ok) => `<div class="wom-empty${ok ? " wom-ok" : ""}">${ok ? "&#10003; " : ""}${esc(msg)}</div>`;
const prio = (p) => `<span class="wom-pr ${esc(p || "Normal")}"><i class="dot ${p === "Emergency" ? "r" : p === "Urgent" ? "o" : "g"}"></i>${esc(__(p || "Normal"))}</span>`;

// ---------- Header
const hr = new Date().getHours();
$(".wom-hello").textContent = (hr < 12 ? __("Good morning") : hr < 17 ? __("Good afternoon") : __("Good evening")) + ", " + (frappe.session.user_fullname || "");
$(".wom-date").textContent = moment().format("dddd, DD MMMM YYYY");
$$("[data-new]").forEach((b) => b.addEventListener("click", () => frappe.new_doc(b.dataset.new)));

// ---------- Department board: list on the left, details of the selected one on the right
const STATUS = [
  { key: "Not Started", cls: "bg-ns" },
  { key: "In Progress", cls: "bg-ip" },
  { key: "Rework Required", cls: "bg-rw" },
  { key: "Pending Confirmation", cls: "bg-pc", label: "Awaiting Confirmation" },
  { key: "Pending Approval", cls: "bg-pa", label: "Awaiting Approval" },
];
const AGES = [
  { key: "lt1", label: "Under 1 day", from: 0, to: 1 },
  { key: "d1_3", label: "1 – 3 days", from: 1, to: 3 },
  { key: "d3_7", label: "3 – 7 days", from: 3, to: 7, cls: "warn" },
  { key: "gt7", label: "Over 7 days", from: 7, to: null, cls: "bad" },
];
let overview = null, snap = null, snap_mine = null, selected = null, req = 0;
const scope_filter = () => (snap && snap.departments.length ? { assigned_department: ["in", snap.departments] } : {});

function render_depts() {
  const box = $(".wom-dlist");
  if (!overview) return;
  const list = overview.departments || [];
  const max = Math.max(1, ...list.map((d) => d.total + d.awaiting));
  const item = (key, name, total, urgent, awaiting, bar) => `
    <button class="wom-d${selected === key ? " on" : ""}" data-key="${esc(key)}">
      <div class="r1"><span class="nm">${esc(name)}</span><span class="ct">${total} <small>${__("pending")}</small></span></div>
      ${bar ? `<div class="trk" title="${esc(__("{0} urgent · {1} pending · {2} awaiting approval", [urgent, total - urgent, awaiting]))}">
        <span style="width:${(urgent / max) * 100}%;background:var(--r)"></span>
        <span style="width:${((total - urgent) / max) * 100}%;background:var(--b)"></span>
        <span style="width:${(awaiting / max) * 100}%;background:var(--o)"></span></div>` : ""}
    </button>`;
  let html = "";
  if (snap_mine && snap_mine.own.length) html += item("", __("My department"), snap_mine.pending, snap_mine.urgent, snap_mine.awaiting, false);
  html += item("__all__", __("Whole factory"), overview.total || 0, 0, overview.awaiting || 0, false);
  html += '<div class="wom-dsep"></div>';
  html += list.length ? list.map((d) => item(d.department, d.label, d.total, d.urgent, d.awaiting, true)).join("")
                      : empty(__("No open work orders."), true);
  box.innerHTML = html;
  $$(".wom-d", box).forEach((b) => b.addEventListener("click", () => select(b.dataset.key)));
}

function render_detail() {
  const s = snap, box = $(".wom-detail");
  const total = STATUS.reduce((a, x) => a + (s.status[x.key] || 0), 0);
  const multi = s.departments.length !== 1;
  const chip = (f, n, label, cls) => `<button class="wom-chip ${n ? cls || "" : "zero"}" data-f="${f}"><b>${n}</b><span>${label}</span></button>`;

  box.innerHTML = `
    <div class="wom-head">
      <div>
        <div class="wom-title">${esc(s.scope === "mine" ? __("My department") + " · " + s.label : s.label)}</div>
        <div class="wom-chips">
          ${chip("pending", s.pending, __("pending"), "")}
          ${chip("urgent", s.urgent, __("urgent"), "r")}
          ${chip("confirming", s.confirming || 0, __("awaiting confirmation"), "v")}
          ${chip("awaiting", s.awaiting, s.oldest_wait != null ? __("awaiting approval · oldest {0}", [dur(s.oldest_wait)]) : __("awaiting approval"), "o")}
        </div>
      </div>
      <button class="wom-link" data-f="pending">${__("Open in list →")}</button>
    </div>

    ${total ? `
    <div class="wom-block">
      <div class="wom-cap">${__("Status")}</div>
      <div class="wom-stack">${STATUS.filter((x) => s.status[x.key]).map((x) =>
        `<span class="${x.cls}" data-st="${esc(x.key)}" title="${esc(__(x.label || x.key))}: ${s.status[x.key]}" style="flex:${s.status[x.key]}"></span>`).join("")}</div>
      <div class="wom-keys">${STATUS.map((x) => `<button class="wom-key${s.status[x.key] ? "" : " zero"}" data-st="${esc(x.key)}"><i class="dot ${x.cls}"></i>${esc(__(x.label || x.key))} <b>${s.status[x.key] || 0}</b></button>`).join("")}</div>
    </div>

    <div class="wom-block">
      <div class="wom-cap">${__("How old is the pending work")}</div>
      <div class="wom-ages">${AGES.map((a) => {
        const n = s.ages[a.key] || 0;
        return `<button class="wom-age ${n ? a.cls || "" : "zero"}" data-age="${a.key}"><b>${n}</b><span>${a.label}</span></button>`;
      }).join("")}</div>
    </div>

    <div class="wom-block">
      <div class="wom-cap">${__("Do these first")}</div>
      ${s.attention.length ? `
      <table class="wom-tbl"><thead><tr>
        <th>${__("Slip")}</th><th>${__("Machine")}</th>${multi ? `<th>${__("Department")}</th>` : ""}
        <th>${__("Status")}</th><th>${__("Priority")}</th><th class="num">${__("Open for")}</th></tr></thead>
      <tbody>${s.attention.map((p) => `
        <tr data-name="${esc(p.name)}">
          <td class="id">${esc(p.name)}</td>
          <td class="mc">${esc(p.machine_name || "")}</td>
          ${multi ? `<td class="mu">${esc(short(p.assigned_department))}</td>` : ""}
          <td class="mu">${esc(__(p.work_status || "Not Started"))}</td>
          <td>${prio(p.priority)}</td>
          <td class="num ${p.age_hours >= 168 ? "t-bad" : p.age_hours >= 72 ? "t-warn" : ""}">${esc(dur(p.age_hours))}</td>
        </tr>`).join("")}</tbody></table>`
      : empty(__("Nothing pending. All work is done."), true)}
    </div>` : `<div class="wom-block">${empty(__("No open work orders here."), true)}</div>`}`;

  $$("[data-f]", box).forEach((b) => b.addEventListener("click", () => {
    if (b.dataset.f === "awaiting") return go_list(Object.assign({ work_status: "Pending Approval" }, scope_filter()));
    if (b.dataset.f === "confirming") return go_list(Object.assign({ work_status: CONFIRMING }, scope_filter()));
    const f = Object.assign({ work_status: ["not in", NOT_PENDING] }, scope_filter());
    if (b.dataset.f === "urgent") f.priority = ["in", ["Urgent", "Emergency"]];
    go_list(f);
  }));
  $$("[data-st]", box).forEach((b) => b.addEventListener("click", () => go_list(Object.assign({ work_status: b.dataset.st }, scope_filter()))));
  $$("[data-age]", box).forEach((b) => b.addEventListener("click", () => {
    const a = AGES.find((x) => x.key === b.dataset.age);
    const at = (days) => moment().subtract(days, "days").format("YYYY-MM-DD HH:mm:ss");
    const creation = a.to == null ? ["<", at(a.from)] : ["between", [at(a.to), at(a.from)]];
    go_list(Object.assign({ work_status: ["not in", NOT_PENDING], creation }, scope_filter()));
  }));
  $$("tbody tr", box).forEach((r) => r.addEventListener("click", () => open_slip(r.dataset.name)));
}


function select(key) {
  selected = key;
  render_depts();
  const my = ++req;
  $(".wom-detail").innerHTML = empty(__("Loading…"));
  frappe.xcall(API + "get_department_snapshot", { department: key || null }).then((r) => {
    if (my !== req) return;
    snap = r;
    render_detail();
  }).catch(() => { $(".wom-detail").innerHTML = empty(__("Could not load.")); });
}

Promise.all([
  frappe.xcall(API + "get_department_snapshot", { department: null }),
  frappe.xcall(API + "get_department_overview"),
]).then(([mine, ov]) => {
  overview = ov;
  snap_mine = mine.scope === "mine" ? mine : null;
  selected = snap_mine ? "" : "__all__";
  snap = mine;
  render_depts();
  render_detail();
}).catch(() => { $(".wom-detail").innerHTML = empty(__("Could not load.")); });

// ---------- Waiting for approval (oldest first) with a time filter
const H = (x) => x.waiting_hours || 0;
const BUCKETS = [
  { key: "", label: "All", test: () => true },
  { key: "b1", label: "0–4 h", test: (x) => H(x) < 4 },
  { key: "b2", label: "4–24 h", test: (x) => H(x) >= 4 && H(x) < 24 },
  { key: "b3", label: "Over 24 h", test: (x) => H(x) >= 24 },
];
let wait_rows = [], bucket = "";
const cur_bucket = () => BUCKETS.find((b) => b.key === bucket);

$("[data-awaiting]").addEventListener("click", () => {
  const names = bucket ? wait_rows.filter(cur_bucket().test).map((x) => x.name) : null;
  go_list(names && names.length ? { name: ["in", names] } : { work_status: "Pending Approval" });
});

function render_wait() {
  const box = $(".wom-wait"), seg = $(".wom-seg");
  if (!wait_rows.length) {
    seg.style.display = "none";
    box.innerHTML = empty(__("Nothing is waiting for approval."), true);
    return;
  }
  seg.innerHTML = BUCKETS.map((b) => `<button class="${b.key === bucket ? "on" : ""}" data-b="${b.key}">${esc(__(b.label))} · ${wait_rows.filter(b.test).length}</button>`).join("");
  $$("button", seg).forEach((b) => b.addEventListener("click", () => { bucket = b.dataset.b; render_wait(); }));

  const rows = wait_rows.filter(cur_bucket().test), limit = bucket ? 50 : 8;
  if (!rows.length) { box.innerHTML = empty(__("Nothing in this range.")); return; }
  box.innerHTML = `
    <table class="wom-tbl"><thead><tr>
      <th>${__("Slip")}</th><th>${__("Machine")}</th><th>${__("Done by")}</th><th>${__("Priority")}</th><th class="num">${__("Waiting for")}</th></tr></thead>
    <tbody>${rows.slice(0, limit).map((p) => `
      <tr data-name="${esc(p.name)}">
        <td class="id">${esc(p.name)}</td>
        <td class="mc">${esc(p.machine_name || "")}</td>
        <td class="mu">${esc(short(p.assigned_department))}</td>
        <td>${prio(p.priority)}</td>
        <td class="num ${H(p) >= 24 ? "t-bad" : H(p) >= 4 ? "t-warn" : ""}">${esc(dur(p.waiting_hours))}</td>
      </tr>`).join("")}</tbody></table>` +
    (rows.length > limit ? `<div class="wom-more">+${rows.length - limit} ${__("more")} · <button class="wom-link" data-more>${__("Open in list →")}</button></div>` : "");
  $$("tbody tr", box).forEach((r) => r.addEventListener("click", () => open_slip(r.dataset.name)));
  const more = box.querySelector("[data-more]");
  if (more) more.addEventListener("click", () => $("[data-awaiting]").click());
}

// ---------- Work Permits: count per step
// The "Work Orders" child page shows work orders only; permits have their own page.
const WO_ONLY = location.pathname.split("/").filter(Boolean).pop() === "work-orders"
  || (frappe.get_route() || []).includes("Work Orders");
if (WO_ONLY) $$("[data-new='Work Permit'], [data-new='HSE Register']").forEach((b) => b.remove());
frappe.xcall(API + "get_permit_summary").then((r) => {
  if (WO_ONLY || !r || !r.allowed) return;
  const box = $(".wom-permits");
  box.style.display = "";
  const c = r.counts || {};
  const tiles = [
    { n: (r.waiting_registers || []).length, l: __("HSE Registers"), s: __("no permit yet"), cls: "warn",
      go: () => frappe.set_route("List", "HSE Register", { status: "Pending" }) },
    { n: c["Draft"] || 0, l: __("Draft"), s: __("being prepared by production"), go: () => plist("Draft") },
    { n: c["Issued"] || 0, l: __("Issued"), s: __("awaiting receiver"), cls: "warn", go: () => plist("Issued") },
    { n: c["Work In Progress"] || 0, l: __("Work in progress"), s: __("in progress"), go: () => plist("Work In Progress") },
    { n: c["Pending HSE Close-out"] || 0, l: __("HSE close-out"), s: __("awaiting HSE"), cls: "warn", go: () => plist("Pending HSE Close-out") },
    { n: (r.expired || []).length, l: __("Expired"), s: __("validity lapsed"), cls: "bad",
      go: () => { frappe.route_options = { name: ["in", r.expired] }; frappe.set_route("List", "Work Permit"); } },
  ];
  const grid = $(".wom-pgrid");
  grid.innerHTML = tiles.map((t, i) => `<button class="wom-pt ${t.n ? t.cls || "" : "zero"}" data-i="${i}"><b>${t.n}</b><span>${esc(t.l)}</span><small>${esc(t.s)}</small></button>`).join("");
  $$(".wom-pt", grid).forEach((b) => b.addEventListener("click", () => tiles[+b.dataset.i].go()));
  $(".wom-permit-month").textContent = __("Closed this month: {0}", [r.closed_month || 0]);
}).catch(() => {});
function plist(state) {
  frappe.route_options = { workflow_state: state };
  frappe.set_route("List", "Work Permit");
}
$("[data-plist]").addEventListener("click", () => frappe.set_route("List", "Work Permit"));
$("[data-pws]").addEventListener("click", () => frappe.set_route("work-permits"));

// ---------- Flow: count per step
let confirm_rows = [];
function render_flow(f, k) {
  k = k || {};
  const st = f.status || {};
  const avg = (v) => (v == null ? "–" : dur(v));
  const n = (k) => st[k] || 0;
  const oldest = (rows) => rows.reduce((m, x) => Math.max(m, x.waiting_hours || 0), 0);
  const steps = [
    { t: __("Assigned"), who: __("Assigned department"), v: n("Not Started"), c: "var(--g)",
      w: __("Not started yet"),
      m: [__("Raised today"), `${k.raised_today || 0} <small>/ ${k.raised_month || 0} ${__("this month")}</small>`],
      go: () => go_list({ work_status: "Not Started" }) },
    { t: __("Repair"), who: __("Assigned department"), v: n("In Progress") + n("Rework Required"), c: "var(--b)",
      w: n("Rework Required") ? __("{0} back for rework", [`<b>${n("Rework Required")}</b>`]) : __("Work in progress"),
      m: [__("Avg repair time"), esc(avg(k.avg_repair))],
      go: () => go_list({ work_status: ["in", ["In Progress", "Rework Required"]] }) },
    { t: __("Requester confirms"), who: __("Requesting department"), v: n(CONFIRMING), c: "var(--v)", cls: "new",
      w: confirm_rows.length ? __("Oldest waiting {0}", [`<b>${esc(dur(oldest(confirm_rows)))}</b>`]) : __("Nothing waiting"),
      m: [__("Avg confirmation wait"), esc(avg(k.avg_confirm))],
      go: () => go_list({ work_status: CONFIRMING }) },
    { t: __("Approval"), who: __("Approver"), v: n("Pending Approval"), c: "var(--o)",
      w: wait_rows.length ? __("Oldest waiting {0}", [`<b>${esc(dur(oldest(wait_rows)))}</b>`]) : __("Nothing waiting"),
      m: [__("Avg approval wait"), esc(k.approved ? avg(k.avg_wait) : "–")],
      go: () => go_list({ work_status: "Pending Approval" }) },
    { t: __("Completed"), who: __("This month"), v: f.completed_month || 0, c: "var(--gr)",
      w: __("Approved and closed"),
      m: [__("Approved today"), String(k.approved_today || 0)],
      go: () => go_list({ work_status: "Completed" }) },
  ];

  // Urgent / emergency work still with departments
  const urgent = k.urgent || 0;
  const r = $(".wom-flow-r");
  r.innerHTML = urgent
    ? `<button class="wom-alert"><i class="dot r"></i>${esc(__("{0} urgent / emergency open", [urgent]))}</button>`
    : `<span class="wom-alert ok">${esc(__("No urgent work open"))}</span>`;
  const ab = r.querySelector("button");
  if (ab) ab.addEventListener("click", () => go_list({ work_status: ["not in", NOT_PENDING], priority: ["in", ["Urgent", "Emergency"]] }));
  // slips saved but never submitted are in no step: shown apart, so the steps add up to the open total
  const dr = $(".wom-drafts");
  const open_total = steps.slice(0, 4).reduce((t, x) => t + (x.v || 0), 0);
  dr.innerHTML = f.drafts
    ? `${esc(__("Open (submitted): {0}", [open_total]))} · <button data-drafts>${esc(__("{0} saved but not submitted", [f.drafts]))}</button> ${esc(__("(not in the steps above)"))}`
    : "";
  const db = dr.querySelector("[data-drafts]");
  if (db) db.addEventListener("click", () => {
    frappe.route_options = { docstatus: 0, work_status: ["!=", "Completed"] };
    frappe.set_route("List", SLIP);
  });
  const box = $(".wom-steps");
  box.innerHTML = steps.map((x, i) => `
    <li><button class="wom-step ${x.cls || ""}${x.v ? "" : " zero"}" data-i="${i}" style="--sc:${x.c}">
      <span class="sn"><i>${i + 1}</i>${esc(x.who)}</span>
      <span class="st">${esc(x.t)}</span>
      <span class="sv">${x.v}</span>
      <span class="sw">${x.w}</span>
      <span class="sm"><span>${esc(x.m[0])}</span><b>${x.m[1]}</b></span>
    </button></li>`).join("");
  $$(".wom-step", box).forEach((b) => b.addEventListener("click", () => steps[+b.dataset.i].go()));
}

// ---------- Waiting for confirmation (requesting department)
$("[data-confirming]").addEventListener("click", () => go_list({ work_status: CONFIRMING }));
function render_confirm(r) {
  const box = $(".wom-confirm");
  confirm_rows = r.rows || [];
  if (r.mine) $(".wom-confirm-sub").innerHTML = esc(__("Work is done. {0} of these need your confirmation: open, check, then Confirm Work Done or Not Satisfied.", [r.mine]));
  if (!confirm_rows.length) { box.innerHTML = empty(__("Nothing is waiting for confirmation."), true); return; }
  const limit = 8;
  box.innerHTML = `
    <table class="wom-tbl"><thead><tr>
      <th>${__("Slip")}</th><th>${__("Machine")}</th><th>${__("Done by")}</th><th>${__("Confirm by")}</th><th>${__("Priority")}</th><th class="num">${__("Waiting for")}</th></tr></thead>
    <tbody>${confirm_rows.slice(0, limit).map((p) => `
      <tr data-c="${esc(p.work_order_completion || "")}" data-name="${esc(p.name)}" class="${p.mine ? "mine" : ""}">
        <td class="id">${esc(p.name)}${p.mine ? `<span class="you">${__("Your confirmation")}</span>` : ""}</td>
        <td class="mc">${esc(p.machine_name || "")}</td>
        <td class="mu">${esc(short(p.assigned_department))}</td>
        <td class="mu">${esc(short(p.requesting_department))}</td>
        <td>${prio(p.priority)}</td>
        <td class="num ${(p.waiting_hours || 0) >= 24 ? "t-bad" : (p.waiting_hours || 0) >= 4 ? "t-warn" : ""}">${esc(dur(p.waiting_hours))}</td>
      </tr>`).join("")}</tbody></table>` +
    (confirm_rows.length > limit ? `<div class="wom-more">+${confirm_rows.length - limit} ${__("more")} · <button class="wom-link" data-cmore>${__("Open in list →")}</button></div>` : "");
  $$("tbody tr", box).forEach((tr) => tr.addEventListener("click", () =>
    tr.dataset.c ? frappe.set_route("Form", COMPLETION, tr.dataset.c) : open_slip(tr.dataset.name)));
  const more = box.querySelector("[data-cmore]");
  if (more) more.addEventListener("click", () => $("[data-confirming]").click());
}

Promise.all([
  frappe.xcall(API + "get_flow_summary"),
  frappe.xcall(API + "get_kpis").catch(() => ({})),
  frappe.xcall(API + "get_awaiting_confirmation").catch(() => ({ rows: [] })),
  frappe.xcall(API + "get_awaiting_approval").catch(() => ({ rows: [] })),
]).then(([f, k, c, a]) => {
  render_confirm(c);
  wait_rows = a.rows || [];
  render_wait();
  render_flow(f, k);
}).catch(() => {
  $(".wom-steps").innerHTML = `<li>${empty(__("Could not load."))}</li>`;
  $(".wom-confirm").innerHTML = empty(__("Could not load."));
  $(".wom-wait").innerHTML = empty(__("Could not load."));
});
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


def _ensure_link(ws, card, link):
    """Link card (jaise 'Reports') mein link na ho to us card ke aakhir mein daal do."""
    if any(l.type == "Link" and l.link_to == link["link_to"] for l in ws.links):
        return
    if link["link_type"] == "Report" and not frappe.db.exists("Report", link["link_to"]):
        return
    if link["link_type"] == "DocType" and not frappe.db.exists("DocType", link["link_to"]):
        return
    rows = [l.as_dict() for l in ws.links]
    for r in rows:
        for k in ("name", "parent", "parentfield", "parenttype", "idx", "creation", "modified", "owner", "modified_by", "doctype"):
            r.pop(k, None)
    out, in_card, placed = [], False, False
    for r in rows:
        if r.get("type") == "Card Break":
            if in_card and not placed:
                out.append(dict(link)); placed = True
            in_card = r.get("label") == card
            if in_card:
                r["link_count"] = (r.get("link_count") or 0) + 1
        out.append(r)
    if in_card and not placed:
        out.append(dict(link)); placed = True
    if placed:
        ws.set("links", out)


OPEN_FILTER = _filters(SUBMITTED, ("work_status", "!=", "Completed"))


def fix_shortcut_counts():
    """'Open Work Orders' shortcut counts only submitted slips (like the command center); it counted Draft and
    Cancelled slips too, so its number never matched the steps. Only the count filter changes."""
    for name in frappe.get_all("Workspace Shortcut", filters={"label": "Open Work Orders", "link_to": SLIP},
                               pluck="name"):
        if frappe.db.get_value("Workspace Shortcut", name, "stats_filter") != OPEN_FILTER:
            frappe.db.set_value("Workspace Shortcut", name, "stats_filter", OPEN_FILTER, update_modified=False)
            print("'Open Work Orders' shortcut: counts submitted slips only")


def update_block():
    """Runs on migrate: refresh only the Command Center block's design and code.
    The workspace layout, shortcuts and links are not touched (only the Open Work Orders count filter)."""
    fix_shortcut_counts()
    if frappe.db.exists("Custom HTML Block", BLOCK):
        doc = frappe.get_doc("Custom HTML Block", BLOCK)
        if (doc.html, doc.style, doc.script) != (BLOCK_HTML, BLOCK_CSS, BLOCK_JS):
            doc.update({"html": BLOCK_HTML, "style": BLOCK_CSS, "script": BLOCK_JS})
            doc.save(ignore_permissions=True)
            print(f"'{BLOCK}' updated")


def build():
    # ---- Number cards
    card_names = []
    for label, color, doctype, filters in NUMBER_CARDS:
        card_names.append(
            _upsert(
                "Number Card",
                label,
                {
                    "label": label,
                    "type": "Document Type",
                    "document_type": doctype,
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

    _ensure_link(ws, "Work Orders", {"type": "Link", "label": "HSE Register", "link_to": "HSE Register", "link_type": "DocType"})
    _ensure_link(ws, "Reports", {"type": "Link", "label": "Work Permit Report", "link_to": "Work Permit Report",
                                 "link_type": "Report", "is_query_report": 1})

    ws.set("number_cards", [{"number_card_name": n, "label": CARD_LABELS.get(n, n)} for n in card_names])
    ws.set("charts", [{"chart_name": n, "label": CHART_LABELS.get(n, n)} for n in chart_names])
    ws.set("custom_blocks", [{"custom_block_name": block, "label": BLOCK}])

    def header(text):
        return {"id": _hid(), "type": "header", "data": {"text": f'<span class="h4"><b>{text}</b></span>', "col": 12}}

    content = [
        {"id": _hid(), "type": "custom_block", "data": {"custom_block_name": block, "col": 12}},
    ]
    content.append(header("Quick Actions"))
    content += [{"id": _hid(), "type": "shortcut", "data": {"shortcut_name": s.label, "col": 3}}
                for s in ws.shortcuts]
    cards = [l.label for l in ws.links if l.type == "Card Break"]
    if cards:
        content.append(header("Reports &amp; Masters"))
        content += [{"id": _hid(), "type": "card", "data": {"card_name": c, "col": 4}} for c in cards]

    ws.content = json.dumps(content)
    ws.save(ignore_permissions=True)

    # Purane number cards / charts saaf karo (agar kahin aur use ho rahe hon to chhor do)
    for doctype, names, keep in (("Number Card", OLD_CARDS, card_names), ("Dashboard Chart", OLD_CHARTS, chart_names)):
        for old in names:
            if old not in keep and frappe.db.exists(doctype, old):
                try:
                    frappe.delete_doc(doctype, old, ignore_permissions=True)
                except Exception:
                    frappe.clear_last_message()
    frappe.db.commit()
    frappe.clear_cache()
    print(f"Workspace '{WS}' updated: {len(card_names)} cards, {len(chart_names)} charts, "
          f"{len(ws.shortcuts)} shortcuts, {len(cards)} link cards.")

    # Separate Work Permits workspace (HSE / Production / Receiver tasks)
    from work_order_management.permit_workspace import build as build_permits

    build_permits()

    # Separate Vehicle Repairs workspace
    from work_order_management.vehicle_workspace import build as build_vehicles

    build_vehicles()

    # Sidebar: Work Order Management > Work Orders / Work Permits / Vehicle Repairs
    from work_order_management.sidebar import build as build_sidebar

    build_sidebar()