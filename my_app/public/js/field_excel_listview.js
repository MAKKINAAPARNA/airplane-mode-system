    frappe.listview_settings['fieldexcel'] = {
    refresh(listview) {
        listview.page.add_inner_button(__('Import Fields from Excel'), () => {
            frappe.call({
                method: 'my_app.my_app.doctype.fieldexcel.fieldexcel.import_fields_from_server_file',
                freeze: true,
                freeze_message: __('Importing fields from Excel, please wait...'),
                callback(r) {
                    if (!r.exc) {
                        frappe.msgprint(__('Fields imported successfully. Please reload the DocType.'));
                        listview.refresh();
                    }
                }
            });
        });
    }
};

// frappe.listview_settings['fieldexcel'] = {
//     refresh(listview) {
//         listview.page.add_inner_button(__('Import'), () => {
//             // TODO: put your import logic or server call here
//             frappe.msgprint(__('Import button clicked'));
//         });
//     },
// };
