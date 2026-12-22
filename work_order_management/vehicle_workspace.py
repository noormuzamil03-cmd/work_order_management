# "Vehicle Repairs" workspace: a child page under Work Order Management in the sidebar.
#   Work Order Management
#     ├─ Work Orders
#     ├─ Work Permits
#     └─ Vehicle Repairs   (this page)
#
# The board on top shows: requests not yet submitted, vehicles waiting for repair,
# what was repaired recently, the month's repair cost and the most repaired vehicles.
# Every list follows the user's normal Vehicle Repair Request permissions (frappe.get_list).
#
#   bench --site <site> execute work_order_management.vehicle_workspace.build
# (also runs on install / migrate through ensure)

import json

import frappe
from frappe import _
from frappe.utils import add_months, date_diff, flt, get_first_day, getdate, today

WS = "Vehicle Repairs"
PARENT = "Work Order Management"
MODULE = "Work Order Management"
DOCTYPE = "Vehicle Repair Request"
BLOCK = "VRR Board"
ROLES = ["System Manager", "HR Manager", "HR User", "Fleet Manager", "Work Order User"]
LIMIT = 8

SHORTCUTS = [
    {"type": "DocType", "link_to": DOCTYPE, "label": "New Vehicle Repair Request", "doc_view": "New",
     "color": "Green"},
    {"type": "DocType", "link_to": DOCTYPE, "label": "Vehicle Repair Requests", "doc_view": "List",
     "color": "Blue"},
]


# ------------------------------------------------------------------ data for the board
def _count(filters):
    r = frappe.get_list(DOCTYPE, filters=filters, fields=["count(name) as n"])
    return int(r[0].n or 0) if r else 0


def _vehicle(r):
    kind = "Car" if r.car else ("Motor Cycle" if r.motor_cycle else "")
    owner = "ATS" if r.ats_vehicle else ("Personal" if r.personal_vehicle else "")
    return " ".join(x for x in (r.make, r.model) if x) or kind, " · ".join(x for x in (kind, owner) if x)


@frappe.whitelist()
def get_vehicle_board() -> dict:
    if not frappe.has_permission(DOCTYPE, "read"):
        return {"allowed": False}

    month_start = get_first_day(today())
    fields = ["name", "vehicle_no", "make", "model", "car", "motor_cycle", "ats_vehicle", "personal_vehicle",
              "employee_name", "department", "date", "workshop", "repair_date", "total_cost"]

    waiting = frappe.get_list(DOCTYPE, filters={"docstatus": 1, "repair_date": ["is", "not set"]},
                              fields=fields, order_by="date asc, creation asc", limit_page_length=0)
    repaired = frappe.get_list(DOCTYPE, filters={"docstatus": 1, "repair_date": ["is", "set"]},
                               fields=fields, order_by="repair_date desc, modified desc", limit_page_length=LIMIT)
    month = frappe.get_list(DOCTYPE, filters={"docstatus": 1, "repair_date": [">=", month_start]},
                            fields=["count(name) as n", "sum(total_cost) as c"])

    since = add_months(getdate(today()), -12)
    top = {}
    for r in frappe.get_list(DOCTYPE, filters={"docstatus": 1, "date": [">=", since]},
                             fields=["vehicle_no", "make", "model", "total_cost"], limit_page_length=0):
        t = top.setdefault(r.vehicle_no, {"vehicle_no": r.vehicle_no, "what": " ".join(
            x for x in (r.make, r.model) if x), "count": 0, "cost": 0.0})
        t["count"] += 1
        t["cost"] += flt(r.total_cost)
    top = sorted(top.values(), key=lambda x: (-x["count"], -x["cost"]))[:5]

    def row(r, mode):
        what, kind = _vehicle(r)
        out = {"name": r.name, "vehicle_no": r.vehicle_no, "what": what, "kind": kind,
               "who": r.employee_name or "", "dept": str(r.department or "").rsplit(" - ", 1)[0]}
        if mode == "waiting":
            out["days"] = max(date_diff(today(), r.date), 0) if r.date else 0
        else:
            out.update(workshop=r.workshop or "", cost=flt(r.total_cost), repair_date=str(r.repair_date or ""))
        return out

    return {
        "allowed": True,
        "can_create": bool(frappe.has_permission(DOCTYPE, "create")),
        "draft": _count({"docstatus": 0}),
        "waiting_count": len(waiting),
        "waiting": [row(r, "waiting") for r in waiting[:LIMIT]],
        "repaired": [row(r, "repaired") for r in repaired],
        "month_repaired": int(month[0].n or 0) if month else 0,
        "month_cost": flt(month[0].c) if month else 0.0,
        "month_requests": _count({"docstatus": ["<", 2], "date": [">=", month_start]}),
        "top": top,
        "month_start": str(month_start),
    }


# ------------------------------------------------------------------ board design
BLOCK_HTML = """
<div class="vrb">
  <header class="vrb-top">
    <div>
      <div class="vrb-hello">Vehicle Repairs</div>
      <div class="vrb-sub">Loading…</div>
    </div>
    <div class="vrb-actions">
      <button class="vrb-btn" data-go="list">All requests</button>
      <button class="vrb-btn primary vrb-new" data-go="new" style="display:none">+ New repair request</button>
    </div>
  </header>

  <section class="vrb-flow"></section>

  <section class="vrb-lanes"><div class="vrb-empty">Loading…</div></section>
</div>
"""

BLOCK_CSS = """
.vrb { --line: var(--border-color); --soft: color-mix(in srgb, var(--text-color) 5%, transparent);
  --b: var(--blue-500, #3b82f6); --r: var(--red-500, #ef4444); --o: var(--orange-500, #f97316); --g: var(--green-600, #16a34a);
  color: var(--text-color); font-size: 13px; line-height: 1.45; }
.vrb * { box-sizing: border-box; }
.vrb button { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; text-align: left; }
.vrb-top { display:flex; flex-wrap:wrap; gap:12px; align-items:flex-end; justify-content:space-between; margin: 4px 0 16px; }
.vrb-hello { font-size:20px; font-weight:600; letter-spacing:-.01em; }
.vrb-sub { color:var(--text-muted); margin-top:2px; }
.vrb-actions { display:flex; gap:8px; flex-wrap:wrap; }
.vrb .vrb-btn { padding:7px 14px; border-radius:8px; border:1px solid var(--line); background:var(--card-bg, #fff); font-weight:500; }
.vrb .vrb-btn:hover { background: var(--soft); }
.vrb .vrb-btn.primary { background:var(--b); border-color:var(--b); color:#fff; }

.vrb-flow { display:grid; grid-template-columns:repeat(5, minmax(0,1fr)); border:1px solid var(--line); border-radius:12px;
  background:var(--card-bg, #fff); overflow:hidden; }
.vrb .vrb-step { position:relative; padding:12px 16px; border-left:1px solid var(--line); }
.vrb .vrb-step:first-child { border-left:0; }
.vrb .vrb-step:hover { background:var(--soft); }
.vrb-step .n { display:block; font-size:24px; font-weight:600; font-variant-numeric:tabular-nums; line-height:1.15; }
.vrb-step .l { display:block; font-size:12.5px; font-weight:600; margin-top:2px; }
.vrb-step .w { display:block; font-size:11.5px; color:var(--text-muted); }
.vrb-step.zero .n { color:var(--text-muted); font-weight:400; }
.vrb-step.warn .n { color:var(--o); } .vrb-step.ok .n { color:var(--g); }
@media (max-width: 1000px) { .vrb-flow { grid-template-columns:repeat(2, minmax(0,1fr)); } .vrb .vrb-step { border-left:0; border-top:1px solid var(--line); } }

.vrb-lanes { display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:16px; margin-top:16px; }
.vrb-lane { border:1px solid var(--line); border-radius:12px; background:var(--card-bg, #fff); overflow:hidden; }
.vrb-lane-h { display:flex; justify-content:space-between; align-items:center; gap:10px; padding:14px 18px; border-bottom:1px solid var(--line); }
.vrb-lane-h .t { font-size:15px; font-weight:600; display:flex; align-items:center; gap:8px; }
.vrb-lane-h .t i { width:10px; height:10px; border-radius:3px; display:inline-block; }
.vrb-lane-h .s { color:var(--text-muted); font-size:12px; margin-top:1px; }
.vrb-badge { font-size:12px; font-weight:700; padding:3px 10px; border-radius:999px; background:var(--soft); white-space:nowrap; }
.vrb-badge.has { background: color-mix(in srgb, var(--o) 14%, transparent); color:var(--o); }
.vrb-rows { padding:8px 10px; display:grid; gap:2px; }
.vrb .vrb-row { display:grid; grid-template-columns: minmax(0,1fr) auto; gap:4px 12px; align-items:center;
  padding:8px 8px; border-radius:8px; width:100%; }
.vrb .vrb-row:hover { background:var(--soft); }
.vrb-row .id { font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.vrb-row .id small { font-weight:400; color:var(--text-muted); margin-left:6px; }
.vrb-row .ar { grid-column:1; color:var(--text-muted); font-size:12px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.vrb-row .ag { grid-row:1 / span 2; grid-column:2; text-align:right; font-variant-numeric:tabular-nums; white-space:nowrap; }
.vrb-row .ag b { display:block; font-weight:700; }
.vrb-row .ag span { display:block; font-size:11.5px; color:var(--text-muted); }
.vrb-row .ag.late b { color:var(--r); } .vrb-row .ag.warn b { color:var(--o); }
.vrb .vrb-more { color:var(--b); font-size:12.5px; font-weight:500; margin:2px 18px 12px; }
.vrb-empty { padding:28px 8px; text-align:center; color:var(--text-muted); grid-column:1 / -1; }
.vrb-clear { padding:22px 18px; color:var(--g); text-align:center; }
"""

BLOCK_JS = """
const el = root_element;
const $ = (s) => el.querySelector(s);
const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
const money = (v) => format_currency(v || 0, frappe.defaults.get_default("currency"), 0);
const DT = "Vehicle Repair Request";
const go_list = (filters) => { frappe.route_options = filters || {}; frappe.set_route("List", DT); };
const open = (name) => frappe.set_route("Form", DT, name);

el.querySelectorAll("[data-go]").forEach((b) => b.addEventListener("click", () => {
  if (b.dataset.go === "new") frappe.new_doc(DT); else go_list({});
}));

function flow(r) {
  const steps = [
    { n: r.draft, l: __("Draft"), w: __("not submitted yet"), go: () => go_list({ docstatus: 0 }) },
    { n: r.waiting_count, l: __("Awaiting repair"), w: __("submitted, no repair date"), tone: "warn",
      go: () => go_list({ docstatus: 1, repair_date: ["is", "not set"] }) },
    { n: r.month_repaired, l: __("Repaired"), w: __("this month"), tone: "ok",
      go: () => go_list({ docstatus: 1, repair_date: [">=", r.month_start] }) },
    { n: money(r.month_cost), raw: r.month_cost, l: __("Repair cost"), w: __("this month"),
      go: () => go_list({ docstatus: 1, repair_date: [">=", r.month_start] }) },
    { n: r.month_requests, l: __("Requests"), w: __("raised this month"),
      go: () => go_list({ date: [">=", r.month_start] }) },
  ];
  const box = $(".vrb-flow");
  box.innerHTML = steps.map((s, i) => {
    const has = s.raw !== undefined ? s.raw : s.n;
    return `<button class="vrb-step ${has ? s.tone || "" : "zero"}" data-i="${i}">
      <span class="n">${esc(s.n)}</span><span class="l">${esc(s.l)}</span><span class="w">${esc(s.w)}</span></button>`;
  }).join("");
  box.querySelectorAll(".vrb-step").forEach((b) => b.addEventListener("click", () => steps[+b.dataset.i].go()));
}

function lane(color, title, sub, badge, body, more) {
  return `<section class="vrb-lane">
    <div class="vrb-lane-h">
      <div><div class="t"><i style="background:${color}"></i>${esc(title)}</div><div class="s">${esc(sub)}</div></div>
      ${badge}
    </div>${body}${more || ""}</section>`;
}

function lanes(r) {
  const days = (d) => d === 0 ? __("today") : d === 1 ? __("1 day") : __("{0} days", [d]);
  const waiting = r.waiting.length
    ? `<div class="vrb-rows">${r.waiting.map((x) => `
        <button class="vrb-row" data-name="${esc(x.name)}">
          <span class="id">${esc(x.vehicle_no)}<small>${esc(x.what)}</small></span>
          <span class="ag ${x.days > 7 ? "late" : x.days > 2 ? "warn" : ""}"><b>${days(x.days)}</b><span>${__("waiting")}</span></span>
          <span class="ar">${esc(x.who)}${x.dept ? " · " + esc(x.dept) : ""}${x.kind ? " · " + esc(x.kind) : ""}</span>
        </button>`).join("")}</div>`
    : `<div class="vrb-clear">${__("No vehicle is waiting for repair.")}</div>`;
  const more = r.waiting_count > r.waiting.length
    ? `<button class="vrb-more" data-more="waiting">${__("View all {0} →", [r.waiting_count])}</button>` : "";

  const repaired = r.repaired.length
    ? `<div class="vrb-rows">${r.repaired.map((x) => `
        <button class="vrb-row" data-name="${esc(x.name)}">
          <span class="id">${esc(x.vehicle_no)}<small>${esc(x.what)}</small></span>
          <span class="ag"><b>${money(x.cost)}</b><span>${esc(frappe.datetime.str_to_user(x.repair_date))}</span></span>
          <span class="ar">${esc(x.workshop || __("Workshop not entered"))} · ${esc(x.who)}</span>
        </button>`).join("")}</div>`
    : `<div class="vrb-empty">${__("No repair recorded yet.")}</div>`;

  const top = r.top.length
    ? `<div class="vrb-rows">${r.top.map((x) => `
        <button class="vrb-row" data-vehicle="${esc(x.vehicle_no)}">
          <span class="id">${esc(x.vehicle_no)}<small>${esc(x.what)}</small></span>
          <span class="ag"><b>${x.count}×</b><span>${money(x.cost)}</span></span>
          <span class="ar">${__("{0} requests in the last 12 months", [x.count])}</span>
        </button>`).join("")}</div>`
    : `<div class="vrb-empty">${__("No requests in the last 12 months.")}</div>`;

  const box = $(".vrb-lanes");
  box.innerHTML =
    lane("#f97316", __("Awaiting repair"), __("Oldest first. Open a request to enter the workshop, repair date and cost."),
      `<span class="vrb-badge ${r.waiting_count ? "has" : ""}">${r.waiting_count ? __("{0} open", [r.waiting_count]) : __("All clear")}</span>`,
      waiting, more) +
    lane("#16a34a", __("Recently repaired"), __("Latest repairs with workshop and cost."), "", repaired) +
    lane("#2563eb", __("Most repaired vehicles"), __("Last 12 months, by number of requests."), "", top);

  box.querySelectorAll("[data-name]").forEach((b) => b.addEventListener("click", () => open(b.dataset.name)));
  box.querySelectorAll("[data-vehicle]").forEach((b) => b.addEventListener("click", () => go_list({ vehicle_no: b.dataset.vehicle })));
  box.querySelectorAll("[data-more]").forEach((b) => b.addEventListener("click", () => go_list({ docstatus: 1, repair_date: ["is", "not set"] })));
}

frappe.xcall("work_order_management.vehicle_workspace.get_vehicle_board").then((r) => {
  if (!r || !r.allowed) {
    $(".vrb-sub").textContent = __("You do not have access to Vehicle Repair Requests.");
    $(".vrb-lanes").innerHTML = "";
    return;
  }
  $(".vrb-sub").textContent = __("Repair requests for company and personal vehicles, from request to repair.");
  if (r.can_create) $(".vrb-new").style.display = "";
  flow(r);
  lanes(r);
}).catch(() => { $(".vrb-lanes").innerHTML = '<div class="vrb-empty">' + __("Could not load.") + "</div>"; });
"""


# ------------------------------------------------------------------ build / ensure
def _upsert(doctype, name, values):
    from work_order_management.workspace_v2 import _upsert as upsert

    return upsert(doctype, name, values)


def _hid():
    from work_order_management.workspace_v2 import _hid as hid

    return hid()


def build():
    if not frappe.db.exists("DocType", DOCTYPE):
        return
    block = _upsert("Custom HTML Block", BLOCK,
                    {"html": BLOCK_HTML, "style": BLOCK_CSS, "script": BLOCK_JS, "private": 0})

    if frappe.db.exists("Workspace", WS):
        ws = frappe.get_doc("Workspace", WS)
        if ws.module and ws.module != MODULE:
            frappe.throw(f"A workspace named '{WS}' already exists in module {ws.module}.")
    else:
        ws = frappe.new_doc("Workspace")
        ws.name = ws.label = ws.title = WS

    values = {"module": MODULE, "public": 1, "icon": "assets", "is_hidden": 0, "for_user": ""}
    if frappe.db.exists("Workspace", PARENT):
        values["parent_page"] = PARENT
        values["sequence_id"] = (frappe.db.get_value("Workspace", PARENT, "sequence_id") or 0) + 0.3
    ws.update(values)
    ws.set("roles", [{"role": r} for r in ROLES if frappe.db.exists("Role", r)])
    ws.set("custom_blocks", [{"custom_block_name": block, "label": BLOCK}])
    ws.set("shortcuts", SHORTCUTS)
    ws.set("links", [])

    content = [
        {"id": _hid(), "type": "custom_block", "data": {"custom_block_name": block, "col": 12}},
        {"id": _hid(), "type": "header", "data": {"text": '<span class="h4"><b>Quick Links</b></span>', "col": 12}},
    ]
    content += [{"id": _hid(), "type": "shortcut", "data": {"shortcut_name": s["label"], "col": 3}} for s in SHORTCUTS]
    ws.content = json.dumps(content)
    ws.insert(ignore_permissions=True) if ws.is_new() else ws.save(ignore_permissions=True)
    frappe.db.commit()
    frappe.clear_cache()
    print(f"Workspace '{WS}' ready under '{PARENT}'")


def ensure():
    """Runs on install / migrate: create the page once; afterwards only refresh the board's code."""
    if not frappe.db.exists("DocType", DOCTYPE):
        return
    if not frappe.db.exists("Workspace", WS):
        build()
        return
    if frappe.db.exists("Custom HTML Block", BLOCK):
        doc = frappe.get_doc("Custom HTML Block", BLOCK)
        if (doc.html, doc.style, doc.script) != (BLOCK_HTML, BLOCK_CSS, BLOCK_JS):
            doc.update({"html": BLOCK_HTML, "style": BLOCK_CSS, "script": BLOCK_JS})
            doc.save(ignore_permissions=True)
            frappe.db.commit()
