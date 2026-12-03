// Copyright (c) 2026, ATS Synthetic
// HSE Register: selecting an area fills in its production department.
// "Create Work Permit" button for the production department (or HSE).
frappe.ui.form.on("HSE Register", {
    setup(frm) {
        const active = () => ({ filters: { status: "Active" } });
        frm.set_query("employee", active);
        frm.set_query("receiver", active);
        frm.set_query("department", () => ({ filters: { is_group: 0 } }));
    },

    area(frm) {
        if (!frm.doc.area) return;
        frappe.xcall("work_order_management.work_order_management.doctype.hse_register.hse_register.department_for_area",
            { area: frm.doc.area }).then((d) => { if (d) frm.set_value("department", d); });
    },

    employee(frm) {
        frm.set_value("card_no", frm.doc.employee || "");
    },

    receiver(frm) {
        frm.set_value("receiver_card_no", frm.doc.receiver || "");
    },

    refresh(frm) {
        if (frm.is_new()) {
            frm.set_intro(__("Select the Area and its production department is filled in automatically. On save, that department is notified to raise a Work Permit."), "blue");
            return;
        }
        const can_create = frappe.user.has_role(["Work Permit User", "HSE User", "System Manager"]);
        frappe.db.get_list("Work Permit", {
            filters: { hse_register: frm.doc.name },
            fields: ["name", "permit_no", "workflow_state"],
            limit: 20,
        }).then((permits) => {
            frm.dashboard.clear_headline();
            if (permits.length) {
                const links = permits.map((p) =>
                    `<a href="/app/work-permit/${encodeURIComponent(p.name)}">${frappe.utils.escape_html(p.permit_no || p.name)}</a>` +
                    ` <span class="text-muted">(${frappe.utils.escape_html(__(p.workflow_state || "Draft"))})</span>`).join(" &nbsp;·&nbsp; ");
                frm.dashboard.set_headline(__("Work Permits: {0}", [links]));
            } else {
                frm.dashboard.set_headline(__("No Work Permit has been raised yet. The production department ({0}) has been notified.",
                    [frappe.utils.escape_html(frm.doc.department || "-")]), "orange");
            }
        });
        if (can_create) {
            frm.add_custom_button(__("Create Work Permit"), () => {
                frappe.new_doc("Work Permit", {
                    hse_register: frm.doc.name,
                    department: frm.doc.department,
                    permit_color: frm.doc.color,
                });
            }).addClass("btn-primary");
        }
    },
});
