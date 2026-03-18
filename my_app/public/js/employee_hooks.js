frappe.ui.form.on("Employee", {
    refresh(frm) {
        frm.add_custom_button("Show Welcome", () => {
            frappe.msgprint(`Welcome ${frm.doc.employee_name}!`);
        });

    },

    department(frm){
        if(frm.doc.department){
            frappe.msgprint(`Department changed to ${frm.doc.department}!`);
        }

    }
});