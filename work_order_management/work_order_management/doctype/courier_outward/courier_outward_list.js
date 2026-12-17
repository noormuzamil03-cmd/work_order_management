frappe.listview_settings["Courier Outward"] = {
	add_fields: ["status"],
	get_indicator(doc) {
		const c = { "Booked": "blue", "In Transit": "orange", "Delivered": "green", "Returned": "red" };
		return [__(doc.status), c[doc.status] || "gray", "status,=," + doc.status];
	},
};
