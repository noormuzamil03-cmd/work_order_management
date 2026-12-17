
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

frappe.ui.form.on("Courier Outward", {
	refresh(frm) {
		cr_track_button(frm);
	},
});
