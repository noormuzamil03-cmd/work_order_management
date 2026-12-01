// Copyright (c) 2026, ATS Synthetic
// HSE Register: area chunte hi production department khud aata hai.
// "Create Work Permit" production department (ya HSE) ke liye.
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
            frm.set_intro(__("Area chunein: us ka production department khud aa jayega. Save karte hi us department ko Work Permit banane ka popup chala jayega."), "blue");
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
                frm.dashboard.set_headline(__("Abhi koi Work Permit nahi bana. Production department ({0}) ko bataya gaya hai.",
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
