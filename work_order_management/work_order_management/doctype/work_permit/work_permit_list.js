// Work Permit list: workflow ka step (aur waqt guzar gaya ho to EXPIRED). Colour alag column/filter mein.
frappe.listview_settings["Work Permit"] = {
	add_fields: ["permit_color", "workflow_state", "permit_date", "valid_from", "valid_until", "valid_until_work_complete",
		"valid_from_date", "valid_until_date",
		"department", "receiver_department"],
	has_indicator_for_draft: 1,
	get_indicator(doc) {
		const st = doc.workflow_state || "Draft";
		if (["Issued", "Work In Progress"].includes(st) && wp_list_expired(doc)) return [__("Expired"), "red", "workflow_state,=," + st];
		const colors = { Draft: "gray", Issued: "blue", "Work In Progress": "purple", "Pending HSE Close-out": "orange",
			Closed: "green", Cancelled: "darkgrey" };
		return [__(st), colors[st] || "gray", "workflow_state,=," + st];
	},
	formatters: {
		permit_color(v) {
			const hex = { Red: "#E03A3A", Green: "#2FA866", Yellow: "#F2B705", Blue: "#2F6FDE" }[v];
			return hex ? `<span style="display:inline-block;width:10px;height:10px;border-radius:50%;background:${hex};margin-right:6px"></span>${__(v)}` : "";
		},
	},
};

function wp_list_expired(doc) {
	const from_date = doc.valid_from_date || doc.permit_date;
	if (doc.valid_until_work_complete || !doc.valid_until || !from_date) return false;
	const start = moment(`${from_date} ${doc.valid_from || "00:00:00"}`);
	let end = moment(`${doc.valid_until_date || from_date} ${doc.valid_until}`);
	if (!doc.valid_until_date && !end.isAfter(start)) end = end.add(1, "day");
	return moment().isAfter(end);
}
