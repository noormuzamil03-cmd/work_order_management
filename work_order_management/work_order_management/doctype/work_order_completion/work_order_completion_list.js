// Work Order Completion — List view: department-wise counts of the current list (click = filter)
frappe.listview_settings["Work Order Completion"] = {
	refresh(listview) {
		// loaded once (frappe.require fetches again on every call)
		if (window.wom_dept_strip) window.wom_dept_strip(listview);
		else frappe.require("/assets/work_order_management/js/wom_dept_strip.js", () => window.wom_dept_strip(listview));
	},
};
