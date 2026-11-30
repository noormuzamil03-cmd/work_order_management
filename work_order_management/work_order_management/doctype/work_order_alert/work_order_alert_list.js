frappe.listview_settings["Work Order Alert"] = {
	add_fields: ["status", "priority"],
	get_indicator(doc) {
		if (doc.status === "Acknowledged") return [__("Acknowledged"), "green", "status,=,Acknowledged"];
		if (doc.status === "Closed") return [__("Closed"), "gray", "status,=,Closed"];
		return [__("Open"), doc.priority === "Normal" ? "orange" : "red", "status,=,Open"];
	},
};
