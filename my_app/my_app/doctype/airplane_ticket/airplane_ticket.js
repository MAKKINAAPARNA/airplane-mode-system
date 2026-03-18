frappe.ui.form.on("Airplane Ticket", {
    validate: function(frm) {
        // Remove duplicate add-ons
        let unique_addons = [];
        let seen_items = new Set();

        (frm.doc.add_ons || []).forEach(row => {
            if (!seen_items.has(row.item)) {
                seen_items.add(row.item);
                unique_addons.push(row);
            }
        });

        if (unique_addons.length !== frm.doc.add_ons.length) {
            frappe.msgprint("Duplicate add-ons were removed!");
            frm.doc.add_ons = unique_addons;
        }

        // Calculate total amount
        let total_addons_amount = 0;
        (frm.doc.add_ons || []).forEach(row => {
            total_addons_amount += row.amount || 0;
        });

        // ✅ Use frm.set_value to ensure it's updated and saved
        frm.set_value('total_amount', (frm.doc.flight_price || 0) + total_addons_amount);
    },
    refresh(frm) {

        frm.add_custom_button("Assign Seat", () => {

            let d = new frappe.ui.Dialog({
                title: "Enter Seat Number",
                fields: [
                    {
                        label: "Seat Number",
                        fieldname: "seat_no",
                        fieldtype: "Data",
                        reqd: 1
                    }
                ],
                primary_action_label: "Set",
                primary_action(values) {
                    frm.set_value("seat", values.seat_no);
                    d.hide();
                }
            });

            d.show();

        }, "Actions");   //  THIS LINE puts it INSIDE the Actions menu
    }
});

