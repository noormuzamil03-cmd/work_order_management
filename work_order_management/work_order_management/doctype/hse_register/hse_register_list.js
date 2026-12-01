// Indicator: status (Pending / OK) + register ka colour
frappe.listview_settings["HSE Register"] = {
    add_fields: ["status", "color", "department"],
    get_indicator(doc) {
        const c = { Green: "green", Red: "red", Blue: "blue", Yellow: "yellow" }[doc.color] || "gray";
        const st = doc.status === "OK" ? "OK" : "Pending";
        return [__(st) + (doc.color ? " · " + __(doc.color) : ""), st === "OK" ? "green" : c, "status,=," + st];
    },
};
