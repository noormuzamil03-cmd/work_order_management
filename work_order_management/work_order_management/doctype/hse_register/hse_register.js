// Copyright (c) 2026, ATS Synthetic
frappe.ui.form.on("HSE Register", {
    setup(frm) {
        const active = () => ({ filters: { status: "Active" } });
        frm.set_query("employee", active);
        frm.set_query("receiver", active);
    },

    employee(frm) {
        frm.set_value("card_no", frm.doc.employee || "");
    },

    receiver(frm) {
        frm.set_value("receiver_card_no", frm.doc.receiver || "");
    },

    before_save(frm) {
        frm._hse_was_new = frm.is_new();
    },

    after_save(frm) {
        // pehli dafa save hote hi Work Permit form khul jaye
        if (frm._hse_was_new) {
            frm._hse_was_new = false;
            open_work_permit(frm);
        }
    },

    refresh(frm) {
        if (!frm.is_new()) {
            frm.add_custom_button(__("Work Permit"), () => open_work_permit(frm), __("Create"));
        }
    },
});

function open_work_permit(frm) {
    frappe.db.get_value("Work Permit", { hse_register: frm.doc.name }, "name").then((r) => {
        const existing = r && r.message && r.message.name;
        if (existing) {
            frappe.set_route("Form", "Work Permit", existing);
        } else {
            frappe.new_doc("Work Permit", { hse_register: frm.doc.name });
        }
    });
}