frappe.listview_settings["Courier Inward"] = {
	add_fields: ["status"],
	get_indicator(doc) {
		const c = { "Received": "orange", "Handed Over": "green", "Returned to Sender": "gray" };
		return [__(doc.status), c[doc.status] || "gray", "status,=," + doc.status];
	},
};
