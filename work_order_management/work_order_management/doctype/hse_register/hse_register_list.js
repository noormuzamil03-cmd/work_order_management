frappe.listview_settings["HSE Register"] = {
    add_fields: ["color", "status"],
    get_indicator(doc) {
        const c = { Green: "green", Red: "red", Blue: "blue", Yellow: "yellow" }[doc.color] || "gray";
        return [__(doc.color || "-"), c, "color,=," + (doc.color || "")];
    },
};