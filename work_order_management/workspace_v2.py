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
    <div>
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
  <div class="wom-grid">
    <section class="wom-card">
      <div class="wom-card-h">
        <div><div class="wom-title">My department</div><div class="wom-sub wom-mydept">Loading…</div></div>
        <button class="wom-link" data-mine>View all</button>
      </div>
      <div class="wom-list wom-mine"><div class="wom-empty">Loading…</div></div>
    </section>
    <section class="wom-card">
      <div class="wom-card-h">
        <div><div class="wom-title">Pending by department</div><div class="wom-sub wom-total">Loading…</div></div>
      </div>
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
.wom { font-family: var(--font-stack, inherit); color: var(--text-color); }
.wom-hero { display:flex; flex-wrap:wrap; gap:16px; align-items:center; justify-content:space-between;
  padding:18px 20px; border-radius:14px; border:1px solid var(--border-color);
  background: linear-gradient(120deg, color-mix(in srgb, var(--primary, #7c5cfc) 16%, var(--card-bg, #fff)), var(--card-bg, #fff) 70%); }
.wom-eyebrow { font-size:11px; letter-spacing:.08em; text-transform:uppercase; color:var(--text-muted); }
.wom-hello { font-size:20px; font-weight:700; margin-top:2px; }
.wom-date { font-size:13px; color:var(--text-muted); margin-top:2px; }
.wom-actions { display:flex; flex-wrap:wrap; gap:8px; }
.wom-btn { font:inherit; font-size:13px; font-weight:600; padding:8px 14px; border-radius:8px; cursor:pointer;
  border:1px solid var(--border-color); background:var(--control-bg, var(--card-bg)); color:var(--text-color); }
.wom-btn:hover { filter:brightness(.97); }
.wom-btn.primary { background:var(--primary, #7c5cfc); border-color:var(--primary, #7c5cfc); color:#fff; }
.wom-grid { display:grid; grid-template-columns: 1.3fr 1fr; gap:14px; margin-top:14px; }
@media (max-width: 900px) { .wom-grid { grid-template-columns: 1fr; } }
.wom-card { border:1px solid var(--border-color); border-radius:14px; background:var(--card-bg, #fff); padding:14px 16px; min-width:0; }
.wom-card-h { display:flex; justify-content:space-between; align-items:flex-start; gap:10px; margin-bottom:10px; }
.wom-title { font-weight:700; font-size:14px; }
.wom-sub { font-size:12.5px; color:var(--text-muted); margin-top:2px; }
.wom-link { font:inherit; font-size:12.5px; font-weight:600; color:var(--primary, #7c5cfc); background:none; border:0; cursor:pointer; padding:2px 0; }
.wom-list { display:flex; flex-direction:column; gap:6px; }
.wom-row { display:flex; align-items:center; gap:10px; padding:9px 10px; border-radius:10px; cursor:pointer;
  border:1px solid var(--border-color); border-left:4px solid var(--blue-500, #3b82f6); }
.wom-row:hover { background:var(--subtle-fg, #f6f6f6); }
.wom-row.Urgent { border-left-color:var(--orange-500, #f97316); }
.wom-row.Emergency { border-left-color:var(--red-500, #ef4444); }
.wom-row .id { font-weight:700; font-size:13px; white-space:nowrap; }
.wom-row .m { flex:1; min-width:0; font-size:13px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.wom-row .age { font-size:12px; color:var(--text-muted); white-space:nowrap; }
.wom-pill { font-size:11px; font-weight:700; padding:1px 8px; border-radius:999px; white-space:nowrap;
  background:var(--blue-100, #dbeafe); color:var(--blue-700, #1d4ed8); }
.wom-pill.Urgent { background:var(--orange-100, #ffedd5); color:var(--orange-700, #c2410c); }
.wom-pill.Emergency { background:var(--red-100, #fee2e2); color:var(--red-700, #b91c1c); }
.wom-pill.st { background:var(--gray-100, #f3f4f6); color:var(--gray-700, #374151); }
.wom-bars { display:flex; flex-direction:column; gap:8px; }
.wom-bar { cursor:pointer; }
.wom-bar-top { display:flex; justify-content:space-between; font-size:13px; margin-bottom:3px; gap:8px; }
.wom-bar-top b { font-variant-numeric: tabular-nums; }
.wom-bar-top .u { color:var(--red-600, #dc2626); font-size:12px; font-weight:600; }
.wom-track { height:8px; border-radius:999px; background:var(--gray-100, #eef0f3); overflow:hidden; }
.wom-fill { height:100%; border-radius:999px; background:var(--primary, #7c5cfc); }
.wom-empty { padding:18px 6px; text-align:center; color:var(--text-muted); font-size:13px; }
.wom-ok { color:var(--green-600, #16a34a); font-weight:600; }
.wom-wide { grid-column: 1 / -1; }
.wom-row.wait { border-left-color:var(--gray-400, #9ca3af); }
.wom-age { font-size:12px; font-weight:700; padding:1px 8px; border-radius:999px; white-space:nowrap;
  background:var(--gray-100, #f3f4f6); color:var(--gray-700, #374151); }
.wom-age.a2 { background:var(--orange-100, #ffedd5); color:var(--orange-700, #c2410c); }
.wom-age.a3 { background:var(--red-100, #fee2e2); color:var(--red-700, #b91c1c); }
.wom-buckets { display:flex; gap:6px; flex-wrap:wrap; margin-top:4px; }
"""

BLOCK_JS = """
const el = root_element;
const $ = (s) => el.querySelector(s);
const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
const SLIP = "Work Order Slip";

const h = new Date().getHours();
const greet = h < 12 ? __("Good morning") : h < 17 ? __("Good afternoon") : __("Good evening");
$(".wom-hello").textContent = greet + ", " + (frappe.session.user_fullname || "");
$(".wom-date").textContent = frappe.datetime.str_to_user(frappe.datetime.get_today());

el.querySelectorAll("[data-new]").forEach((b) => b.addEventListener("click", () => frappe.new_doc(b.dataset.new)));

let mine_depts = [];
$("[data-mine]").addEventListener("click", () => {
  if (!mine_depts.length) return frappe.set_route("List", SLIP);
  frappe.route_options = { docstatus: 1, assigned_department: ["in", mine_depts], work_status: ["not in", ["Completed", "Pending Approval"]] };
  frappe.set_route("List", SLIP);
});

frappe.xcall("work_order_management.dept_alerts.get_my_pending").then((r) => {
  mine_depts = r.departments || [];
  const box = $(".wom-mine");
  if (!mine_depts.length) {
    $(".wom-mydept").textContent = __("Your user is not linked to an Employee with a department.");
    box.innerHTML = '<div class="wom-empty">' + __("Link your user in the Employee record to see your department's work orders here.") + "</div>";
    return;
  }
  const rows = r.pending || [];
  $(".wom-mydept").innerHTML = esc((r.labels || []).join(", ")) + " · " +
    (rows.length ? __("{0} pending", [rows.length]) : '<span class="wom-ok">' + __("All clear") + "</span>");
  if (!rows.length) { box.innerHTML = '<div class="wom-empty wom-ok">&#10003; ' + __("Nothing pending for your department.") + "</div>"; return; }
  const order = { Emergency: 0, Urgent: 1, Normal: 2 };
  rows.sort((a, b) => (order[a.priority] ?? 3) - (order[b.priority] ?? 3));
  box.innerHTML = rows.slice(0, 7).map((p) => `
    <div class="wom-row ${esc(p.priority)}" data-name="${esc(p.name)}">
      <span class="id">${esc(p.name)}</span>
      <span class="m">${esc(p.machine_name || "")}</span>
      <span class="wom-pill st">${esc(__(p.work_status || "Not Started"))}</span>
      <span class="wom-pill ${esc(p.priority)}">${esc(__(p.priority || "Normal"))}</span>
      <span class="age">${esc(frappe.datetime.prettyDate(p.creation))}</span>
    </div>`).join("") + (rows.length > 7 ? '<div class="wom-sub" style="text-align:center">+' + (rows.length - 7) + " " + __("more") + "</div>" : "");
  box.querySelectorAll(".wom-row").forEach((row) => row.addEventListener("click", () => frappe.set_route("Form", SLIP, row.dataset.name)));
}).catch(() => { $(".wom-mine").innerHTML = '<div class="wom-empty">' + __("Could not load.") + "</div>"; });

frappe.xcall("work_order_management.dept_alerts.get_department_overview").then((r) => {
  const list = r.departments || [];
  $(".wom-total").textContent = __("{0} pending (work not done)", [r.total || 0]) +
    (r.awaiting ? " · " + __("{0} awaiting approval", [r.awaiting]) : "");
  const box = $(".wom-bars");
  if (!list.length) { box.innerHTML = '<div class="wom-empty wom-ok">&#10003; ' + __("No open work orders.") + "</div>"; return; }
  const max = Math.max(1, ...list.map((d) => d.total));
  box.innerHTML = list.slice(0, 8).map((d) => `
    <div class="wom-bar" data-dept="${esc(d.department)}">
      <div class="wom-bar-top"><span>${esc(d.label)}</span>
        <span>${d.urgent ? '<span class="u">' + d.urgent + " " + __("urgent") + "</span> · " : ""}${d.awaiting ? '<span class="wom-sub">' + d.awaiting + " " + __("awaiting approval") + "</span> · " : ""}<b>${d.total}</b></span></div>
      <div class="wom-track"><div class="wom-fill" style="width:${Math.max(4, Math.round((d.total / max) * 100))}%"></div></div>
    </div>`).join("");
  box.querySelectorAll(".wom-bar").forEach((b) => b.addEventListener("click", () => {
    frappe.route_options = { docstatus: 1, assigned_department: b.dataset.dept, work_status: ["not in", ["Completed", "Pending Approval"]] };
    frappe.set_route("List", SLIP);
  }));
}).catch(() => { $(".wom-bars").innerHTML = '<div class="wom-empty">' + __("Could not load.") + "</div>"; });

$("[data-awaiting]").addEventListener("click", () => {
  frappe.route_options = { docstatus: 1, work_status: "Pending Approval" };
  frappe.set_route("List", SLIP);
});

const age_label = (h) => {
  if (h == null) return "";
  if (h < 1) return Math.round(h * 60) + " min";
  if (h < 24) return h.toFixed(1) + " h";
  return Math.floor(h / 24) + "d " + Math.round(h % 24) + "h";
};
frappe.xcall("work_order_management.dept_alerts.get_awaiting_approval").then((r) => {
  const rows = r.rows || [];
  const box = $(".wom-wait");
  const b1 = rows.filter((x) => (x.waiting_hours || 0) < 4).length;
  const b2 = rows.filter((x) => (x.waiting_hours || 0) >= 4 && (x.waiting_hours || 0) < 24).length;
  const b3 = rows.filter((x) => (x.waiting_hours || 0) >= 24).length;
  $(".wom-wait-sub").innerHTML = rows.length
    ? __("{0} work orders are done and waiting for the approver. This time is not counted against the departments.", [rows.length]) +
      '<div class="wom-buckets"><span class="wom-age">' + b1 + " · 0-4 h</span>" +
      '<span class="wom-age a2">' + b2 + " · 4-24 h</span>" +
      '<span class="wom-age a3">' + b3 + " · 24 h+</span></div>"
    : '<span class="wom-ok">' + __("Nothing waiting for approval.") + "</span>";
  if (!rows.length) { box.innerHTML = '<div class="wom-empty wom-ok">&#10003; ' + __("All done work is approved.") + "</div>"; return; }
  box.innerHTML = rows.slice(0, 8).map((p) => {
    const h = p.waiting_hours || 0;
    const cls = h >= 24 ? "a3" : h >= 4 ? "a2" : "";
    const dept = (p.assigned_department || "").replace(/ - [^-]+$/, "");
    return `
    <div class="wom-row wait" data-name="${esc(p.name)}">
      <span class="id">${esc(p.name)}</span>
      <span class="m">${esc(p.machine_name || "")} <span class="wom-sub">· ${esc(dept)}</span></span>
      <span class="wom-pill ${esc(p.priority)}">${esc(__(p.priority || "Normal"))}</span>
      <span class="wom-age ${cls}">${esc(age_label(p.waiting_hours))}</span>
    </div>`;
  }).join("") + (rows.length > 8 ? '<div class="wom-sub" style="text-align:center">+' + (rows.length - 8) + " " + __("more") + "</div>" : "");
  box.querySelectorAll(".wom-row").forEach((row) => row.addEventListener("click", () => frappe.set_route("Form", SLIP, row.dataset.name)));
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
    content += [{"id": _hid(), "type": "number_card", "data": {"number_card_name": n, "col": 4}} for n in card_names]
    content.append(header("Quick Actions"))
    content += [{"id": _hid(), "type": "shortcut", "data": {"shortcut_name": s.label, "col": 3}} for s in ws.shortcuts]
    content.append(header("Analytics"))
    content += [{"id": _hid(), "type": "chart", "data": {"chart_name": n, "col": 6}} for n in chart_names]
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