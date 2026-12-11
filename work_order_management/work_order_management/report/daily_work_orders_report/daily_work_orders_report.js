frappe.query_reports["Daily Work Orders Report"] = {
	filters: [
		{ fieldname: "from_date", label: __("From Date"), fieldtype: "Date", default: frappe.datetime.get_today(), reqd: 1 },
		{ fieldname: "to_date", label: __("To Date"), fieldtype: "Date", default: frappe.datetime.get_today(), reqd: 1 },
		{
			fieldname: "status",
			label: __("Status"),
			fieldtype: "Select",
			options: ["", "Open", "Not Completed", "Not Started", "In Progress", "Rework Required", "Pending Confirmation", "Pending Approval", "Completed"].join("\n"),
			description: __("Open = repair abhi baqi · Not Completed = open + awaiting approval"),
		},
		{ fieldname: "receiving_department", label: __("Receiving Department"), fieldtype: "Link", options: "Department" },
		{ fieldname: "issuing_department", label: __("Issuing Department"), fieldtype: "Link", options: "Department" },
		{ fieldname: "priority", label: __("Priority"), fieldtype: "Select", options: "\nEmergency\nUrgent\nNormal" },
	],

	onload(report) {
		const open_print = (as_pdf) => {
			frappe.ui.get_print_settings(
				as_pdf,
				(print_settings) => {
					print_settings.orientation = "Landscape";
					as_pdf ? report.pdf_report(print_settings) : report.print_report(print_settings);
				},
				report.report_doc && report.report_doc.letter_head
			);
		};
		report.page.add_inner_button(__("Print"), () => open_print(false)).addClass("btn-primary");
		report.page.add_inner_button(__("PDF"), () => open_print(true));
	},

	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (!data) return value;
		const f = column.fieldname;
		if (f === "status") {
			const colors = { "Not Started": "gray", "In Progress": "blue", "Pending Confirmation": "purple", "Pending Approval": "orange", "Rework Required": "red", Completed: "green" };
			const label = data.status === "Pending Approval" ? __("Awaiting Approval")
				: data.status === "Pending Confirmation" ? __("Awaiting Confirmation") : value;
			return `<span class="indicator-pill ${colors[data.status] || "gray"}">${label}</span>`;
		}
		if (f === "priority" && data.priority !== "Normal") {
			const c = data.priority === "Emergency" ? "var(--red-500)" : "var(--orange-500)";
			return `<span style="color:${c};font-weight:600;">${value}</span>`;
		}
		if (f === "downtime" && data.stage === "repair_open") return `<span style="color:var(--red-500);font-weight:600;">${value}</span>`;
		if (f === "approval_wait" && data.stage === "waiting") return `<span style="color:var(--orange-600);font-weight:600;">${value}</span>`;
		if (f === "total_time" && data.stage !== "done") return `<span style="color:var(--text-muted);">${value}</span>`;
		if (f === "rework_count" && data.rework_count > 0) return `<span style="color:var(--red-500);font-weight:600;">${value}</span>`;
		return value;
	},
};
