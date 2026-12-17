
function cr_track_button(frm) {
	if (!frm.doc.courier_service || !frm.doc.tracking_no) return;
	frappe.db.get_value("Courier Service", frm.doc.courier_service, "tracking_url").then((r) => {
		const url = (r.message || {}).tracking_url;
		if (url) {
			frm.add_custom_button(__("Track Online"), () =>
				window.open(url.replace("{0}", encodeURIComponent(frm.doc.tracking_no.trim())), "_blank"));
		}
	});
}

const CIN_API = "work_order_management.work_order_management.doctype.courier_inward.courier_inward.";

frappe.ui.form.on("Courier Inward", {
	refresh(frm) {
		cr_track_button(frm);
		if (frm.is_new() || frm.doc.status !== "Received") return;
		frm.add_custom_button(__("Hand Over"), () => {
			const d = new frappe.ui.Dialog({
				title: __("Hand over courier"),
				fields: [
					{ fieldname: "employee", fieldtype: "Link", options: "Employee", label: __("Handed over to"),
					  reqd: 1, default: frm.doc.employee },
					{ fieldname: "remarks", fieldtype: "Small Text", label: __("Remarks") },
				],
				primary_action_label: __("Hand Over"),
				primary_action(v) {
					frappe.xcall(CIN_API + "hand_over", { name: frm.doc.name, employee: v.employee, remarks: v.remarks })
						.then(() => { d.hide(); frm.reload_doc(); frappe.show_alert({ message: __("Handed over"), indicator: "green" }); });
				},
			});
			d.show();
		}).addClass("btn-primary");
		frm.add_custom_button(__("Return to Sender"), () => {
			frappe.prompt({ fieldname: "remarks", fieldtype: "Small Text", label: __("Why is it returned?"), reqd: 1 },
				(v) => frappe.xcall(CIN_API + "return_to_sender", { name: frm.doc.name, remarks: v.remarks }).then(() => frm.reload_doc()),
				__("Return to Sender"), __("Return"));
		}, __("More"));
	},
});
