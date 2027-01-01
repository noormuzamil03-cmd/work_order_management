frappe.query_reports["Employee Leave Encashment Report"] = {
	filters: [
		{
			fieldname: "from_date",
			label: __("Date From"),
			fieldtype: "Date",
			// the current calendar year: 1 January
			default: `${frappe.datetime.get_today().slice(0, 4)}-01-01`,
		},
		{
			fieldname: "to_date",
			label: __("To"),
			fieldtype: "Date",
			// the current calendar year: 31 December
			default: `${frappe.datetime.get_today().slice(0, 4)}-12-31`,
		},
		{
			fieldname: "status",
			label: __("Status"),
			fieldtype: "Select",
			options: ["All", "Draft", "Submitted", "Cancelled"].join("\n"),
			default: "All",
		},
		{
			fieldname: "pay_mode",
			label: __("Pay Mode"),
			fieldtype: "Select",
			options: ["All", "Bank", "Cash", "Cheque"].join("\n"),
			default: "All",
		},
		{
			fieldname: "cadre",
			label: __("Cader ID"),
			fieldtype: "Link",
			options: "Employee Grade",
		},
		{
			fieldname: "summary",
			label: __("Summary"),
			fieldtype: "Select",
			options: ["None", "Department", "Designation", "Pay Mode"].join("\n"),
			default: "None",
		},
		{
			fieldname: "bank_sheet",
			label: __("Bank Sheet"),
			fieldtype: "Check",
		},
		{
			fieldname: "show_cadre",
			label: __("Cader"),
			fieldtype: "Check",
		},
	],

	onload: function (report) {
		const open_print = (as_pdf) => {
			frappe.ui.get_print_settings(
				as_pdf,
				(settings) => (as_pdf ? report.pdf_report(settings) : report.print_report(settings)),
				report.report_doc && report.report_doc.letter_head,
				report.get_visible_columns()
			);
		};
		report.page.add_inner_button(__("Print"), () => open_print(false));
		report.page.add_inner_button(__("PDF"), () => open_print(true));

		// Paid Leave below zero: give the Leave Encashment part of the Gratuity loan installment back
		// and move it to the loan's next installment (loan_management app)
		if (frappe.user.has_role("HR Manager") || frappe.user.has_role("System Manager")) {
			report.page.add_inner_button(__("Fix Negative Paid Leave"), () => {
				const filters = report.get_filter_values();
				frappe.call({
					method: "loan_management.encashment_payout_fix.preview",
					args: { filters },
					freeze: true,
					callback: (r) => {
						const plans = r.message || [];
						if (!plans.length) {
							frappe.msgprint(__("No employee has a negative Paid Leave."));
							return;
						}
						const money = (v) => format_currency(v || 0);
						const esc = frappe.utils.escape_html;
						const rows = plans
							.map((p) => {
								const lines = p.items.map((i) => `${esc(i.loan)}: ${money(i.add)} &rarr; ${frappe.datetime.str_to_user(i.row_date)} installment ${money(i.current_installment)} &rarr; <b>${money(i.new_installment)}</b>` +
									(i.extra > 0 ? ` <span class="text-muted">(${money(i.move)} ${__("from encashment")} + ${money(i.extra)} ${__("extra")})</span>` : ""));
								if (p.new_loan > 0) {
									lines.push(`${__("New loan (no Gratuity loan installment to add to)")}: <b>${money(p.new_loan)}</b> &rarr; ${__("one installment on")} ${frappe.datetime.str_to_user(p.new_loan_date)}`);
								}
								const moves = lines.length ? lines.join("<br>") : `<span class="text-muted">${__("Nothing can be done")}</span>`;
								const left = p.still_negative > 0 ? `<span class="text-danger">${money(-p.still_negative)}</span>` : "0";
								return `<tr><td>${esc(p.employee)}<br>${esc(p.employee_name || "")}</td>
									<td class="text-right">${money(p.paid_leave)}</td><td>${moves}</td><td class="text-right">${left}</td></tr>`;
							})
							.join("");
						const movable = plans.filter((p) => p.items.length || p.new_loan > 0).map((p) => p.employee);
						const d = new frappe.ui.Dialog({
							title: __("Fix Negative Paid Leave"),
							size: "extra-large",
							fields: [{
								fieldname: "html",
								fieldtype: "HTML",
								options: `<p>${__("The amount that is short is taken out of the Advance Taken (payout becomes 0) and recovered with the next salary: added to the Gratuity loan's next installment, or, if there is none, as a new one-installment loan. These installments are locked; only Administrator can change them.")}</p>
									<table class="table table-bordered table-sm"><thead><tr>
									<th>${__("Employee")}</th><th class="text-right">${__("Paid Leave Now")}</th><th>${__("What will happen")}</th><th class="text-right">${__("Still Negative After")}</th>
									</tr></thead><tbody>${rows}</tbody></table>`,
							}],
							primary_action_label: __("Apply to {0} employee(s)", [movable.length]),
							primary_action() {
								if (!movable.length) { d.hide(); return; }
								frappe.call({
									method: "loan_management.encashment_payout_fix.apply",
									args: { filters, employees: movable },
									freeze: true,
									freeze_message: __("Adjusting..."),
									callback: (res) => {
										d.hide();
										const out = res.message || [];
										const failed = out.filter((x) => x.error).length;
										frappe.show_alert({
											message: __("{0} employee(s) fixed", [out.length - failed]) + (failed ? ", " + __("{0} failed (see Error Log)", [failed]) : ""),
											indicator: failed ? "orange" : "green",
										});
										report.refresh();
									},
								});
							},
						});
						d.show();
					},
				});
			});
		}
	},

	formatter: function (value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (data && column.fieldname === "status" && data.status) {
			const color = data.status.includes("Draft") ? "red" : (data.status.includes("Cancelled") ? "gray" : "green");
			value = `<span class="indicator-pill ${color}">${value}</span>`;
		}
		if (data && data.is_total) {
			value = `<b>${value}</b>`;
		}
		return value;
	},
};