# "Work Permits" workspace: HSE, Production aur Receiver ko alag alag dikhe ke un ka kaam kahan hai.
#   bench --site <site> execute work_order_management.permit_workspace.build
# (workspace_v2.build bhi ise chala deta hai)

import json

import frappe

WS = "Work Permits"
MODULE = "Work Order Management"
BLOCK = "WP Board"
ROLES = ["HSE User", "Work Permit User", "System Manager"]

SHORTCUTS = [
    {"type": "DocType", "link_to": "HSE Register", "label": "New HSE Register", "doc_view": "New", "color": "Green"},
    {"type": "DocType", "link_to": "HSE Register", "label": "HSE Registers", "doc_view": "List", "color": "Grey"},
    {"type": "DocType", "link_to": "Work Permit", "label": "Work Permits", "doc_view": "List", "color": "Blue"},
    {"type": "Report", "link_to": "Work Permit Report", "label": "Work Permit Report", "is_query_report": 1,
     "report_ref_doctype": "Work Permit", "color": "Grey"},
]

BLOCK_HTML = """
<div class="wpb">
  <header class="wpb-top">
    <div>
      <div class="wpb-hello">Work Permits</div>
      <div class="wpb-sub wpb-who">Loading…</div>
    </div>
    <div class="wpb-actions">
      <button class="wpb-btn" data-go="report">Work Permit Report</button>
      <button class="wpb-btn" data-go="list">All permits</button>
      <button class="wpb-btn primary wpb-new" data-go="new" style="display:none">+ HSE Register</button>
    </div>
  </header>

  <section class="wpb-flow"></section>

  <section class="wpb-lanes"><div class="wpb-empty">Loading…</div></section>
</div>
"""

BLOCK_CSS = """
.wpb { --line: var(--border-color); --soft: color-mix(in srgb, var(--text-color) 5%, transparent);
  --b: var(--blue-500, #3b82f6); --r: var(--red-500, #ef4444); --o: var(--orange-500, #f97316); --g: var(--green-600, #16a34a);
  color: var(--text-color); font-size: 13px; line-height: 1.45; }
.wpb * { box-sizing: border-box; }
.wpb button { font: inherit; color: inherit; background: none; border: 0; padding: 0; cursor: pointer; text-align: left; }
.wpb-top { display:flex; flex-wrap:wrap; gap:12px; align-items:flex-end; justify-content:space-between; margin: 4px 0 16px; }
.wpb-hello { font-size:20px; font-weight:600; letter-spacing:-.01em; }
.wpb-sub { color:var(--text-muted); margin-top:2px; }
.wpb-actions { display:flex; gap:8px; flex-wrap:wrap; }
.wpb .wpb-btn { padding:7px 14px; border-radius:8px; border:1px solid var(--line); background:var(--card-bg, #fff); font-weight:500; }
.wpb .wpb-btn:hover { background: var(--soft); }
.wpb .wpb-btn.primary { background:var(--b); border-color:var(--b); color:#fff; }

/* pipeline: har step par kitne */
.wpb-flow { display:grid; grid-template-columns:repeat(6, minmax(0,1fr)); border:1px solid var(--line); border-radius:12px;
  background:var(--card-bg, #fff); overflow:hidden; }
.wpb .wpb-step { position:relative; padding:12px 16px; border-left:1px solid var(--line); }
.wpb .wpb-step:first-child { border-left:0; }
.wpb .wpb-step:hover { background:var(--soft); }
.wpb-step .n { display:block; font-size:24px; font-weight:600; font-variant-numeric:tabular-nums; line-height:1.15; }
.wpb-step .l { display:block; font-size:12.5px; font-weight:600; margin-top:2px; }
.wpb-step .w { display:block; font-size:11.5px; color:var(--text-muted); }
.wpb-step.zero .n { color:var(--text-muted); font-weight:400; }
.wpb-step.warn .n { color:var(--o); } .wpb-step.bad .n { color:var(--r); } .wpb-step.ok .n { color:var(--g); }
@media (max-width: 1000px) { .wpb-flow { grid-template-columns:repeat(3, minmax(0,1fr)); } .wpb .wpb-step { border-left:0; border-top:1px solid var(--line); } }

/* lanes */
.wpb-lanes { display:grid; grid-template-columns:repeat(auto-fit, minmax(320px, 1fr)); gap:16px; margin-top:16px; }
.wpb-lane { border:1px solid var(--line); border-radius:12px; background:var(--card-bg, #fff); overflow:hidden; }
.wpb-lane-h { display:flex; justify-content:space-between; align-items:center; gap:10px; padding:14px 18px; border-bottom:1px solid var(--line); }
.wpb-lane-h .t { font-size:15px; font-weight:600; display:flex; align-items:center; gap:8px; }
.wpb-lane-h .t i { width:10px; height:10px; border-radius:3px; display:inline-block; }
.wpb-lane-h .s { color:var(--text-muted); font-size:12px; margin-top:1px; }
.wpb-badge { font-size:12px; font-weight:700; padding:3px 10px; border-radius:999px; background:var(--soft); white-space:nowrap; }
.wpb-badge.has { background: color-mix(in srgb, var(--b) 14%, transparent); color:var(--b); }
.wpb-task { padding:12px 18px 10px; border-top:1px solid var(--line); }
.wpb-task:first-of-type { border-top:0; }
.wpb .wpb-task-h { display:flex; justify-content:space-between; gap:10px; width:100%; align-items:baseline; }
.wpb-task-h .tt { font-weight:600; }
.wpb-task-h .c { font-weight:700; font-variant-numeric:tabular-nums; min-width:28px; text-align:right; }
.wpb-task.zero .tt, .wpb-task.zero .c { color:var(--text-muted); font-weight:500; }
.wpb-task.warn .c { color:var(--o); } .wpb-task.bad .c { color:var(--r); }
.wpb-task .hint { color:var(--text-muted); font-size:12px; margin-top:1px; }
.wpb-rows { margin-top:8px; display:grid; gap:2px; }
.wpb .wpb-row { display:grid; grid-template-columns: 14px auto minmax(0,1fr) auto; gap:10px; align-items:center;
  padding:7px 8px; border-radius:8px; width:100%; }
.wpb .wpb-row:hover { background:var(--soft); }
.wpb-row .dot { width:10px; height:10px; border-radius:50%; background:var(--line); }
.wpb-row .id { font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.wpb-row .ar { color:var(--text-muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.wpb-row .ag { font-size:12px; color:var(--text-muted); white-space:nowrap; font-variant-numeric:tabular-nums; }
.wpb-row .x { color:var(--r); font-weight:700; font-size:11px; margin-left:6px; }
.wpb-row .note { grid-column: 2 / -1; color:var(--r); font-size:12px; margin-top:-2px; }
.wpb .wpb-more { color:var(--b); font-size:12.5px; font-weight:500; margin:4px 8px 2px; }
.wpb-empty { padding:28px 8px; text-align:center; color:var(--text-muted); grid-column:1 / -1; }
.wpb-clear { padding:18px; color:var(--g); text-align:center; }
"""

BLOCK_JS = """
const el = root_element;
const $ = (s) => el.querySelector(s);
const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
const HEX = { Red: "#E03A3A", Green: "#2FA866", Yellow: "#F2B705", Blue: "#2F6FDE" };
const LANE_COLOR = { hse: "#16a34a", production: "#2563eb", receiver: "#f97316" };

const go_list = (doctype, filters) => { frappe.route_options = filters || {}; frappe.set_route("List", doctype); };
el.querySelectorAll("[data-go]").forEach((b) => b.addEventListener("click", () => {
  const g = b.dataset.go;
  if (g === "report") frappe.set_route("query-report", "Work Permit Report");
  else if (g === "list") frappe.set_route("List", "Work Permit");
  else frappe.new_doc("HSE Register");
}));

function flow(r) {
  const o = r.overview || {};
  const steps = [
    { n: r.waiting_registers || 0, l: __("HSE Register"), w: __("permit nahi bana"), tone: "warn", go: () => go_list("HSE Register", { status: "Pending" }) },
    { n: o["Draft"] || 0, l: __("Draft"), w: __("production"), go: () => go_list("Work Permit", { workflow_state: "Draft" }) },
    { n: o["Issued"] || 0, l: __("Issued"), w: __("receiver"), tone: "warn", go: () => go_list("Work Permit", { workflow_state: "Issued" }) },
    { n: o["Work In Progress"] || 0, l: __("Work in progress"), w: __("kaam jaari"), go: () => go_list("Work Permit", { workflow_state: "Work In Progress" }) },
    { n: o["Pending HSE Close-out"] || 0, l: __("HSE close-out"), w: __("HSE"), tone: "warn", go: () => go_list("Work Permit", { workflow_state: "Pending HSE Close-out" }) },
    { n: r.closed_month || 0, l: __("Closed"), w: __("is mahine"), tone: "ok", go: () => go_list("Work Permit", { workflow_state: "Closed" }) },
  ];
  const box = $(".wpb-flow");
  box.innerHTML = steps.map((s, i) => `<button class="wpb-step ${s.n ? s.tone || "" : "zero"}" data-i="${i}">
    <span class="n">${s.n}</span><span class="l">${esc(s.l)}</span><span class="w">${esc(s.w)}</span></button>`).join("");
  box.querySelectorAll(".wpb-step").forEach((b) => b.addEventListener("click", () => steps[+b.dataset.i].go()));
}

function lanes(r) {
  const box = $(".wpb-lanes");
  if (!r.lanes.length) { box.innerHTML = '<div class="wpb-empty">' + __("Aap ke liye koi Work Permit kaam nahi.") + "</div>"; return; }
  const routes = [];
  box.innerHTML = r.lanes.map((lane) => `
    <section class="wpb-lane">
      <div class="wpb-lane-h">
        <div><div class="t"><i style="background:${LANE_COLOR[lane.key] || "#999"}"></i>${esc(lane.title)}</div><div class="s">${esc(lane.subtitle)}</div></div>
        <span class="wpb-badge ${lane.total ? "has" : ""}">${lane.total ? __("{0} kaam", [lane.total]) : __("Sab clear")}</span>
      </div>
      ${lane.tasks.map((t) => {
        const ri = routes.push(t.route) - 1;
        return `<div class="wpb-task ${t.count ? t.tone || "" : "zero"}">
          <button class="wpb-task-h" data-route="${ri}"><span class="tt">${esc(t.title)}</span><span class="c">${t.count}</span></button>
          ${t.count ? `<div class="hint">${esc(t.hint)}</div>
          <div class="wpb-rows">${t.rows.map((x) => `
            <button class="wpb-row" data-dt="${esc(x.doctype)}" data-name="${esc(x.name)}">
              <span class="dot" style="${HEX[x.colour] ? "background:" + HEX[x.colour] : ""}"></span>
              <span class="id">${esc(x.id)}${x.expired ? `<span class="x">${__("EXPIRED")}</span>` : ""}</span>
              <span class="ar">${esc(x.area)}${x.who ? " · " + esc(x.who) : ""}</span>
              <span class="ag">${esc(x.age)}</span>
              ${x.note ? `<span class="note">&#8617; ${esc(x.note)}</span>` : ""}
            </button>`).join("")}</div>
          ${t.count > t.rows.length ? `<button class="wpb-more" data-route="${ri}">${__("Sab {0} dekhein →", [t.count])}</button>` : ""}` : ""}
        </div>`;
      }).join("")}
    </section>`).join("");
  box.querySelectorAll("[data-route]").forEach((b) => b.addEventListener("click", () => {
    const rt = routes[+b.dataset.route];
    go_list(rt.doctype, rt.filters);
  }));
  box.querySelectorAll(".wpb-row").forEach((b) => b.addEventListener("click", () => frappe.set_route("Form", b.dataset.dt, b.dataset.name)));
}

frappe.xcall("work_order_management.permit_board.get_permit_board").then((r) => {
  if (!r || !r.allowed) {
    $(".wpb-who").textContent = __("Work Permit ka koi role nahi (HSE User / Work Permit User).");
    $(".wpb-lanes").innerHTML = "";
    return;
  }
  const who = r.is_admin ? __("Administrator: sab departments, sab permits")
    : r.is_hse ? __("HSE team: sab permits") : __("Department: {0}", [r.departments.join(", ") || "-"]);
  $(".wpb-who").textContent = who + " · " + __("aap ka kaam neeche hai");
  if (r.is_hse || r.is_admin) $(".wpb-new").style.display = "";
  flow(r);
  lanes(r);
}).catch(() => { $(".wpb-lanes").innerHTML = '<div class="wpb-empty">' + __("Could not load.") + "</div>"; });
"""


def _upsert(doctype, name, values):
    from work_order_management.workspace_v2 import _upsert as upsert

    return upsert(doctype, name, values)


def _hid():
    from work_order_management.workspace_v2 import _hid as hid

    return hid()


def build():
    if not frappe.db.exists("DocType", "Work Permit"):
        return
    block = _upsert("Custom HTML Block", BLOCK,
                    {"html": BLOCK_HTML, "style": BLOCK_CSS, "script": BLOCK_JS, "private": 0})

    if frappe.db.exists("Workspace", WS):
        ws = frappe.get_doc("Workspace", WS)
    else:
        ws = frappe.new_doc("Workspace")
        ws.label = WS
        ws.title = WS
        ws.name = WS
    ws.update({"module": MODULE, "public": 1, "icon": "file", "is_hidden": 0, "for_user": ""})
    ws.set("roles", [{"role": r} for r in ROLES if frappe.db.exists("Role", r)])
    ws.set("custom_blocks", [{"custom_block_name": block, "label": BLOCK}])
    ws.set("shortcuts", [s for s in SHORTCUTS
                         if (s["type"] == "Report" and frappe.db.exists("Report", s["link_to"]))
                         or (s["type"] == "DocType" and frappe.db.exists("DocType", s["link_to"]))])

    content = [
        {"id": _hid(), "type": "custom_block", "data": {"custom_block_name": block, "col": 12}},
        {"id": _hid(), "type": "header", "data": {"text": '<span class="h4"><b>Quick Links</b></span>', "col": 12}},
    ]
    content += [{"id": _hid(), "type": "shortcut", "data": {"shortcut_name": s.label, "col": 3}} for s in ws.shortcuts]
    ws.content = json.dumps(content)
    if ws.is_new():
        ws.insert(ignore_permissions=True)
    else:
        ws.save(ignore_permissions=True)
    frappe.db.commit()
    print(f"Workspace '{WS}' ready: {len(ws.shortcuts)} shortcuts")
