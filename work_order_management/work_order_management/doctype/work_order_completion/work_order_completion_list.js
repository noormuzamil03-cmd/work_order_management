// Work Order Completion — List view: department-wise counts of the current list (click = filter)
frappe.listview_settings["Work Order Completion"] = {
	refresh(listview) {
		frappe.require("/assets/work_order_management/js/wom_dept_strip.js", () => window.wom_dept_strip(listview));
	},
};
