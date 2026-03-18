// Copyright (c) 2025, aparna and contributors
// For license information, please see license.txt


frappe.ui.form.on("Airline", {
    refresh(frm) {
        

        // Add link only if website exists
        if (frm.doc.website) {
            frm.add_web_link(frm.doc.website, "Visit Website");
        }
    }
});
