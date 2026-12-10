# Copyright (c) 2026, ATS Synthetic (Pvt) Ltd
# HTML / CSS / JS of the "Attendance Check Dashboard" custom block (see attendance_check_dashboard.build).

BLOCK_HTML = """
<div class="acd">
  <div class="acd-head">
    <div>
      <div class="acd-title">Attendance Check</div>
      <div class="acd-sub"><span class="acd-day"></span><span class="acd-live" title="Updates by itself when anyone saves checks"><i></i>Live</span></div>
    </div>
    <div class="acd-ctrl">
      <button class="acd-btn icon" data-act="prev" title="Previous day">&#8249;</button>
      <input class="acd-in" type="date" data-f="date">
      <button class="acd-btn icon" data-act="next" title="Next day">&#8250;</button>
      <button class="acd-btn" data-act="latest" title="Latest day with attendance">Latest</button>
      <select class="acd-in acd-dept" data-f="department"><option value="">All Departments</option></select>
      <button class="acd-btn icon" data-act="refresh" title="Refresh">&#8635;</button>
      <button class="acd-btn primary" data-act="tool">Open Checking Tool</button>
    </div>
  </div>

  <div class="acd-kpis">
    <div class="acd-kpi" data-go="total" title="Open the attendance list of this day">
      <span class="acd-kl">Total Attendance</span>
      <b data-k="total">–</b>
      <small data-k="total_note">&nbsp;</small>
    </div>
    <div class="acd-kpi ok" data-go="checked" title="Show the checked records">
      <span class="acd-kl">Checked</span>
      <div class="acd-ringrow">
        <b data-k="checked">–</b>
        <svg class="acd-ring" viewBox="0 0 36 36"><circle class="bg" cx="18" cy="18" r="15.9"/><circle class="fg" cx="18" cy="18" r="15.9" stroke-dasharray="0 100"/><text x="18" y="21" data-k="pct">0%</text></svg>
      </div>
      <small data-k="checked_note">&nbsp;</small>
    </div>
    <div class="acd-kpi bad" data-go="unchecked" title="Show the records still to check">
      <span class="acd-kl">Not Checked</span>
      <b data-k="unchecked">–</b>
      <small>Click to see who is left</small>
    </div>
    <div class="acd-kpi acc" data-go="checkers" title="Who checked">
      <span class="acd-kl">Checked By</span>
      <b data-k="checkers">–</b>
      <small data-k="checkers_note">&nbsp;</small>
    </div>
  </div>

  <div class="acd-prog" data-go="unchecked" title="Show the records still to check">
    <div class="acd-progbar"><i data-k="bar"></i></div>
    <span data-k="bar_note"></span>
  </div>

  <div class="acd-grid">
    <section class="acd-card" data-sec="checkers">
      <h4>Checked by <small>who checked how many</small></h4>
      <div class="acd-list" data-k="checker_list"></div>
    </section>
    <section class="acd-card">
      <h4>Departments <small>not checked first</small></h4>
      <div class="acd-list acd-scroll" data-k="dept_list"></div>
    </section>
  </div>

  <div class="acd-grid">
    <section class="acd-card">
      <h4>Last 7 days <small>click a day to open it</small></h4>
      <div data-k="trend"></div>
      <div class="acd-legend"><span><i class="t"></i>Attendance</span><span><i class="c"></i>Checked</span></div>
    </section>
    <section class="acd-card">
      <h4>By status <small>checked / total</small></h4>
      <div class="acd-status" data-k="status"></div>
    </section>
  </div>

  <section class="acd-card">
    <h4>Latest checks <small>most recent first</small></h4>
    <div class="acd-list" data-k="recent"></div>
  </section>
</div>
"""

BLOCK_CSS = """
:host { display:block; }
.acd { --acc:#8b1a1a; --acc-soft:rgba(139,26,26,.10); --g:#2e7d32; --g-soft:rgba(46,125,50,.12); --r:#c0392b; --r-soft:rgba(192,57,43,.10);
  --o:#b26a00; --line:var(--border-color, #e2e6e9); --bg:var(--card-bg, #fff); --soft:var(--subtle-fg, rgba(0,0,0,.035));
  --txt:var(--text-color, #1f272e); --mut:var(--text-muted, #6b7280);
  font-family: var(--font-stack, Inter, system-ui, sans-serif); color:var(--txt); padding:4px 2px 8px; }
.acd * { box-sizing:border-box; }
.acd-head { display:flex; justify-content:space-between; align-items:flex-end; gap:16px; flex-wrap:wrap; margin-bottom:14px; }
.acd-title { font-size:22px; font-weight:700; letter-spacing:-.2px; }
.acd-sub { color:var(--mut); font-size:13px; margin-top:2px; display:flex; gap:12px; align-items:center; }
.acd-live { display:inline-flex; align-items:center; gap:5px; font-size:11px; font-weight:600; color:var(--g); background:var(--g-soft); padding:2px 8px; border-radius:20px; }
.acd-live i { width:6px; height:6px; border-radius:50%; background:var(--g); animation:acdp 1.8s infinite; }
@keyframes acdp { 0%,100%{opacity:1} 50%{opacity:.25} }
.acd-ctrl { display:flex; gap:6px; align-items:center; flex-wrap:wrap; }
.acd-in, .acd-btn { height:32px; border:1px solid var(--line); background:var(--bg); color:var(--txt); border-radius:8px; padding:0 10px; font-size:13px; font-family:inherit; }
.acd-dept { max-width:220px; }
.acd-btn { cursor:pointer; font-weight:500; }
.acd-btn:hover { background:var(--soft); }
.acd-btn.icon { width:32px; padding:0; font-size:18px; line-height:1; }
.acd-btn.primary { background:var(--acc); border-color:var(--acc); color:#fff; }
.acd-btn.primary:hover { filter:brightness(1.1); background:var(--acc); }

.acd-kpis { display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:12px; }
.acd-kpi { position:relative; background:var(--bg); border:1px solid var(--line); border-radius:12px; padding:14px 16px 12px; cursor:pointer; transition:box-shadow .15s, transform .15s; overflow:hidden; }
.acd-kpi::before { content:""; position:absolute; left:0; top:0; bottom:0; width:4px; background:var(--mut); }
.acd-kpi.ok::before { background:var(--g); } .acd-kpi.bad::before { background:var(--r); } .acd-kpi.acc::before { background:var(--acc); }
.acd-kpi:hover { box-shadow:0 4px 14px rgba(0,0,0,.08); transform:translateY(-1px); }
.acd-kl { font-size:11.5px; text-transform:uppercase; letter-spacing:.5px; color:var(--mut); font-weight:600; }
.acd-kpi b { display:block; font-size:30px; font-weight:700; margin:4px 0 2px; font-variant-numeric:tabular-nums; }
.acd-kpi.ok b { color:var(--g); } .acd-kpi.bad b { color:var(--r); }
.acd-kpi small { font-size:12px; color:var(--mut); }
.acd-ringrow { display:flex; align-items:center; justify-content:space-between; }
.acd-ring { width:54px; height:54px; transform:rotate(-90deg); }
.acd-ring circle { fill:none; stroke-width:3.6; }
.acd-ring .bg { stroke:var(--line); } .acd-ring .fg { stroke:var(--g); stroke-linecap:round; transition:stroke-dasharray .6s; }
.acd-ring text { transform:rotate(90deg); transform-origin:18px 18px; font-size:8.5px; font-weight:700; text-anchor:middle; fill:var(--txt); }

.acd-prog { display:flex; align-items:center; gap:12px; margin:14px 0; cursor:pointer; }
.acd-progbar { flex:1; height:10px; background:var(--r-soft); border-radius:10px; overflow:hidden; }
.acd-progbar i { display:block; height:100%; width:0; background:linear-gradient(90deg, var(--g), #43a047); border-radius:10px; transition:width .6s; }
.acd-prog span { font-size:12.5px; color:var(--mut); white-space:nowrap; }

.acd-grid { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-bottom:12px; }
.acd-card { background:var(--bg); border:1px solid var(--line); border-radius:12px; padding:14px 16px; }
.acd-card h4 { margin:0 0 10px; font-size:14px; font-weight:700; display:flex; justify-content:space-between; align-items:baseline; }
.acd-card h4 small { font-weight:400; color:var(--mut); font-size:12px; }
.acd-scroll { max-height:330px; overflow:auto; }
.acd-row { display:grid; align-items:center; gap:10px; padding:8px 6px; border-radius:8px; cursor:pointer; font-size:13px; }
.acd-row:hover { background:var(--soft); }
.acd-row + .acd-row { border-top:1px dashed var(--line); }
.acd-chk { grid-template-columns:30px 1fr 70px 120px; }
.acd-dep { grid-template-columns:1fr 150px 92px; }
.acd-rec { grid-template-columns:1fr 1fr 130px 120px; }
.acd-av { width:30px; height:30px; border-radius:50%; background:var(--acc-soft); color:var(--acc); display:flex; align-items:center; justify-content:center; font-weight:700; font-size:12px; }
.acd-nm b { display:block; font-weight:600; }
.acd-nm small, .acd-mut { color:var(--mut); font-size:11.5px; }
.acd-num { text-align:right; font-weight:700; font-variant-numeric:tabular-nums; }
.acd-mini { height:7px; background:var(--r-soft); border-radius:6px; overflow:hidden; }
.acd-mini i { display:block; height:100%; background:var(--g); border-radius:6px; }
.acd-share { height:5px; background:var(--soft); border-radius:6px; overflow:hidden; margin-top:4px; }
.acd-share i { display:block; height:100%; background:var(--acc); }
.acd-pill { display:inline-block; padding:2px 8px; border-radius:20px; font-size:11.5px; font-weight:600; }
.acd-pill.ok { background:var(--g-soft); color:var(--g); } .acd-pill.bad { background:var(--r-soft); color:var(--r); }
.acd-empty { text-align:center; color:var(--mut); padding:22px 8px; font-size:13px; }

.acd-status { display:grid; grid-template-columns:repeat(auto-fill, minmax(150px, 1fr)); gap:8px; }
.acd-st { border:1px solid var(--line); border-radius:10px; padding:10px 12px; cursor:pointer; }
.acd-st:hover { background:var(--soft); }
.acd-st span { font-size:12px; color:var(--mut); font-weight:600; }
.acd-st b { display:block; font-size:18px; margin:2px 0 6px; font-variant-numeric:tabular-nums; }
.acd-st b em { font-style:normal; font-size:12px; color:var(--mut); font-weight:500; }

.acd-trend { width:100%; height:190px; display:block; }
.acd-trend .grp { cursor:pointer; }
.acd-trend .grp:hover rect.t { opacity:.75; }
.acd-trend rect.t { fill:var(--line); } .acd-trend rect.c { fill:var(--acc); }
.acd-trend rect.sel { stroke:var(--acc); stroke-width:1.5; fill:none; }
.acd-trend text { fill:var(--mut); font-size:10px; text-anchor:middle; font-family:inherit; }
.acd-trend text.v { fill:var(--txt); font-weight:600; }
.acd-legend { display:flex; gap:16px; font-size:12px; color:var(--mut); margin-top:4px; }
.acd-legend i { display:inline-block; width:10px; height:10px; border-radius:3px; margin-right:5px; vertical-align:-1px; }
.acd-legend i.t { background:var(--line); } .acd-legend i.c { background:var(--acc); }

.acd.loading .acd-kpi b, .acd.loading .acd-list { opacity:.45; }
@media (max-width: 1100px) { .acd-kpis { grid-template-columns:repeat(2, minmax(0,1fr)); } .acd-grid { grid-template-columns:1fr; } }
@media (max-width: 600px) { .acd-kpis { grid-template-columns:1fr; } .acd-rec { grid-template-columns:1fr 1fr; } }
"""

BLOCK_JS = r"""
const el = root_element;
const API = "work_order_management.attendance_check_dashboard.";
const $ = (s) => el.querySelector(s);
const $$ = (s) => el.querySelectorAll(s);
const esc = (v) => frappe.utils.escape_html(v == null ? "" : String(v));
const num = (v) => (Number(v) || 0).toLocaleString("en-PK");
const pct = (a, b) => (b ? Math.round((a / b) * 1000) / 10 : 0);
const set = (k, html) => { const n = el.querySelector('[data-k="' + k + '"]'); if (n) n.innerHTML = html; };
const initials = (n) => (n || "?").split(" ").filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();
const tm = (d) => (d ? moment(d).format("hh:mm a") : "");
const dshort = (d) => moment(d).format("DD MMM");
const short_dept = (d) => (d || "No Department").replace(/ - [^-]+$/, "");

const state = { date: null, department: "", data: null };
const box = $(".acd");

// ---------- controls
const date_in = $('[data-f="date"]');
const dept_in = $('[data-f="department"]');
frappe.xcall(API + "get_departments").then((list) => {
  dept_in.innerHTML = '<option value="">' + __("All Departments") + "</option>" +
    (list || []).map((d) => `<option value="${esc(d)}">${esc(d)}</option>`).join("");
  dept_in.value = state.department;
}).catch(() => {});
date_in.addEventListener("change", () => { state.date = date_in.value || null; load(); });
dept_in.addEventListener("change", () => { state.department = dept_in.value; load(); });
el.querySelector('[data-act="prev"]').addEventListener("click", () => shift(-1));
el.querySelector('[data-act="next"]').addEventListener("click", () => shift(1));
el.querySelector('[data-act="latest"]').addEventListener("click", () => { state.date = null; load(); });
el.querySelector('[data-act="refresh"]').addEventListener("click", () => load());
el.querySelector('[data-act="tool"]').addEventListener("click", () => frappe.set_route("attendance-checking-tool"));
function shift(n) { if (!state.date) return; state.date = frappe.datetime.add_days(state.date, n); load(); }

// ---------- clicks on cards
const go_attendance = () => {
  const o = { attendance_date: state.date, docstatus: 1 };
  if (state.department) o.department = state.department;
  frappe.route_options = o;
  frappe.set_route("List", "Attendance");
};
el.querySelector('[data-go="total"]').addEventListener("click", go_attendance);
el.querySelector('[data-go="checked"]').addEventListener("click", () => records({ kind: "checked" }, __("Checked")));
$$('[data-go="unchecked"]').forEach((n) => n.addEventListener("click", () => records({ kind: "unchecked" }, __("Not Checked"))));
el.querySelector('[data-go="checkers"]').addEventListener("click", () => el.querySelector('[data-sec="checkers"]').scrollIntoView({ behavior: "smooth", block: "center" }));

// ---------- data
let req = 0;
function load() {
  const my = ++req;
  box.classList.add("loading");
  frappe.xcall(API + "get_dashboard", { date: state.date, department: state.department || null })
    .then((d) => { if (my === req) render(d); })
    .catch(() => {})
    .finally(() => { if (my === req) box.classList.remove("loading"); });
}

function render(d) {
  state.data = d;
  state.date = d.date;
  date_in.value = d.date;
  $(".acd-day").textContent = moment(d.date).format("dddd, DD MMMM YYYY") + (d.date === d.today ? " · " + __("Today") : "");

  const p = pct(d.checked, d.total);
  set("total", num(d.total));
  set("total_note", d.total ? __("{0} departments", [d.departments.length]) : __("No attendance on this day yet"));
  set("checked", num(d.checked));
  set("pct", Math.round(p) + "%");
  el.querySelector(".acd-ring .fg").setAttribute("stroke-dasharray", p + " 100");
  set("checked_note", __("{0}% of the day", [p]));
  set("unchecked", num(d.unchecked));
  set("checkers", num(d.checkers.length));
  set("checkers_note", d.checkers.length ? __("Last check {0}", [tm(d.checkers.map((c) => c.last_at).sort().pop())]) : __("Nobody has checked yet"));
  el.querySelector('[data-k="bar"]').style.width = p + "%";
  set("bar_note", __("{0} of {1} checked · {2} left", [num(d.checked), num(d.total), num(d.unchecked)]));

  // checked by
  set("checker_list", d.checkers.length ? d.checkers.map((c) => `
    <div class="acd-row acd-chk" data-user="${esc(c.user)}" title="${esc(__("Show what {0} checked", [c.name]))}">
      <div class="acd-av">${esc(initials(c.name))}</div>
      <div class="acd-nm"><b>${esc(c.name)}</b><small>${esc(c.user)}</small>
        <div class="acd-share"><i style="width:${pct(c.n, d.checked)}%"></i></div></div>
      <div class="acd-num">${num(c.n)}<div class="acd-mut">${pct(c.n, d.checked)}%</div></div>
      <div class="acd-mut" style="text-align:right">${tm(c.first_at)}${c.first_at !== c.last_at ? " – " + tm(c.last_at) : ""}</div>
    </div>`).join("") : `<div class="acd-empty">${__("No attendance has been checked on this day")}</div>`);
  el.querySelectorAll(".acd-chk").forEach((r) => r.addEventListener("click", () => {
    const c = d.checkers.find((x) => x.user === r.dataset.user);
    records({ kind: "checked", checked_by: r.dataset.user }, __("Checked by {0}", [c ? c.name : r.dataset.user]));
  }));

  // departments
  set("dept_list", d.departments.length ? d.departments.map((x) => {
    const left = x.total - x.checked;
    return `<div class="acd-row acd-dep" data-dept="${esc(x.department)}" title="${esc(x.department || __("No Department"))}">
      <div class="acd-nm"><b>${esc(short_dept(x.department))}</b><small>${num(x.checked)} / ${num(x.total)} ${__("checked")}</small></div>
      <div class="acd-mini"><i style="width:${pct(x.checked, x.total)}%"></i></div>
      <div style="text-align:right">${left ? `<span class="acd-pill bad">${num(left)} ${__("left")}</span>` : `<span class="acd-pill ok">&#10003; ${__("Done")}</span>`}</div>
    </div>`;
  }).join("") : `<div class="acd-empty">${__("No attendance")}</div>`);
  el.querySelectorAll(".acd-dep").forEach((r) => r.addEventListener("click", () => {
    const x = d.departments.find((y) => y.department === r.dataset.dept);
    const left = x ? x.total - x.checked : 0;
    records({ kind: left ? "unchecked" : "checked", department_exact: r.dataset.dept },
      (left ? __("Not Checked") : __("Checked")) + " · " + (r.dataset.dept || __("No Department")));
  }));

  // status
  set("status", d.status.length ? d.status.map((s) => `
    <div class="acd-st" data-status="${esc(s.status)}" title="${esc(__("Show {0} records", [s.status]))}">
      <span>${esc(__(s.status))}</span>
      <b>${num(s.checked)} <em>/ ${num(s.total)}</em></b>
      <div class="acd-mini"><i style="width:${pct(s.checked, s.total)}%"></i></div>
    </div>`).join("") : `<div class="acd-empty">${__("No attendance")}</div>`);
  el.querySelectorAll(".acd-st").forEach((r) => r.addEventListener("click", () =>
    records({ kind: "all", status: r.dataset.status }, __(r.dataset.status))));

  // trend
  render_trend(d);

  // latest checks
  set("recent", d.recent.length ? d.recent.map((r) => `
    <div class="acd-row acd-rec" data-att="${esc(r.attendance)}" title="${esc(__("Open attendance"))}">
      <div class="acd-nm"><b>${esc(r.employee_name)}</b><small>${esc(r.employee)} · ${esc(short_dept(r.department))}</small></div>
      <div class="acd-nm"><b>${esc(r.name)}</b><small>${esc(__(r.status))}</small></div>
      <div class="acd-mut">${moment(r.checked_at).format("DD MMM, hh:mm a")}</div>
      <div style="text-align:right"><span class="acd-pill ok">&#10003; ${__("Checked")}</span></div>
    </div>`).join("") : `<div class="acd-empty">${__("No checks yet")}</div>`);
  el.querySelectorAll(".acd-rec").forEach((r) => r.addEventListener("click", () => frappe.set_route("Form", "Attendance", r.dataset.att)));
}

function render_trend(d) {
  const W = 560, H = 190, top = 18, bottom = 28, n = d.trend.length, gw = W / n;
  const max = Math.max(1, ...d.trend.map((t) => t.total));
  const h = (v) => ((H - top - bottom) * v) / max;
  let svg = `<svg class="acd-trend" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">`;
  d.trend.forEach((t, i) => {
    const x = i * gw + gw * 0.2, bw = gw * 0.6, base = H - bottom;
    svg += `<g class="grp" data-date="${t.date}"><title>${dshort(t.date)}: ${num(t.checked)} / ${num(t.total)} ${__("checked")}</title>
      <rect x="${i * gw}" y="0" width="${gw}" height="${H}" fill="transparent"/>
      <rect class="t" x="${x}" y="${base - h(t.total)}" width="${bw}" height="${h(t.total)}" rx="3"/>
      <rect class="c" x="${x}" y="${base - h(t.checked)}" width="${bw}" height="${h(t.checked)}" rx="3"/>
      ${t.date === d.date ? `<rect class="sel" x="${x - 2}" y="${base - h(t.total) - 2}" width="${bw + 4}" height="${h(t.total) + 2}" rx="4"/>` : ""}
      <text class="v" x="${x + bw / 2}" y="${base - h(t.total) - 5}">${t.total ? pct(t.checked, t.total) + "%" : ""}</text>
      <text x="${x + bw / 2}" y="${H - 10}">${dshort(t.date)}</text></g>`;
  });
  svg += "</svg>";
  set("trend", svg);
  el.querySelectorAll(".acd-trend .grp").forEach((g) => g.addEventListener("click", () => { state.date = g.dataset.date; load(); }));
}

// ---------- drill-down dialog
function records(opts, title) {
  const args = { date: state.date, kind: opts.kind, department: opts.department_exact === undefined ? (state.department || null) : null,
    status: opts.status || null, checked_by: opts.checked_by || null };
  frappe.xcall(API + "get_records", args).then((rows) => {
    if (opts.department_exact !== undefined) rows = rows.filter((r) => (r.department || "") === opts.department_exact);
    const dlg = new frappe.ui.Dialog({
      title: `${title} · ${moment(state.date).format("DD MMM YYYY")} (${rows.length})`,
      size: "extra-large",
      fields: [{ fieldtype: "Data", fieldname: "q", placeholder: __("Search name, ID or department") }, { fieldtype: "HTML", fieldname: "list" }],
      primary_action_label: __("Open Checking Tool"),
      primary_action() { dlg.hide(); frappe.set_route("attendance-checking-tool"); },
    });
    const paint = (q) => {
      q = (q || "").toLowerCase();
      const list = rows.filter((r) => !q || [r.employee, r.employee_name, r.department, r.checked_by].join(" ").toLowerCase().includes(q));
      dlg.fields_dict.list.$wrapper.html(list.length ? `
        <div style="max-height:60vh;overflow:auto">
        <table class="table table-sm table-hover" style="font-size:13px;margin:0">
          <thead style="position:sticky;top:0;background:var(--card-bg)"><tr>
            <th>#</th><th>${__("ID")}</th><th>${__("Name")}</th><th>${__("Department")}</th><th>${__("Status")}</th>
            <th>${__("In")}</th><th>${__("Out")}</th><th>${__("Checked By")}</th><th>${__("Checked At")}</th></tr></thead>
          <tbody>${list.map((r, i) => `<tr data-att="${esc(r.attendance)}" style="cursor:pointer">
            <td>${i + 1}</td><td>${esc(r.employee)}</td><td><b>${esc(r.employee_name)}</b></td><td>${esc(short_dept(r.department))}</td>
            <td>${esc(__(r.status))}</td><td>${esc(r.in_time)}</td><td>${esc(r.out_time)}</td>
            <td>${r.checked_by ? esc(r.checked_by) : `<span style="color:#c0392b">${__("Not checked")}</span>`}</td>
            <td>${r.checked_at ? moment(r.checked_at).format("DD MMM, hh:mm a") : ""}</td></tr>`).join("")}</tbody>
        </table></div>` : `<div class="text-muted text-center" style="padding:30px">${__("Nothing to show")}</div>`);
      dlg.fields_dict.list.$wrapper.find("tr[data-att]").on("click", function () { dlg.hide(); frappe.set_route("Form", "Attendance", this.dataset.att); });
    };
    dlg.fields_dict.q.$input.on("input", (e) => paint(e.target.value));
    paint("");
    dlg.show();
  });
}

// ---------- live: refresh when anyone saves checks in the Attendance Checking Tool
if (window.__acd_rt) frappe.realtime.off("attendance_checked", window.__acd_rt);
window.__acd_rt = () => { if (document.body.contains(el) || el.isConnected) load(); };
frappe.realtime.on("attendance_checked", window.__acd_rt);

load();
"""
