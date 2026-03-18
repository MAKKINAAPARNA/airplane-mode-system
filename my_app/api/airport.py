# File: apps/my_app/my_app/api/airport.py
import frappe

@frappe.whitelist()
def get_module_doctypes():
    return frappe.get_all(
        "DocType", 
        filters={"module": "my_app", "custom": 0}, 
        fields=["name"], 
        order_by="name"
    )

@frappe.whitelist()
def get_doctype_list_data(doctype):
    # 1. Get DocType meta
    meta = frappe.get_meta(doctype)
    
    # 2. Pick fields to show in table
    # Best practice: show fields marked as "In List View"
    fields = [
        {
            "label": df.label,
            "fieldname": df.fieldname
        }
        for df in meta.fields 
        if df.in_list_view and df.fieldtype not in ["Section Break", "Column Break"]
    ]
    
    # Fallback if no list-view fields are set
    if not fields:
        fields = [
            {
                "label": df.label,
                "fieldname": df.fieldname
            }
            for df in meta.fields 
            if df.fieldtype in ["Data", "Int", "Float", "Link"]
        ][:4]
    
    fieldnames = ["name"] + [f["fieldname"] for f in fields]
    
    # 3. Fetch records
    records = frappe.get_all(
        doctype, 
        fields=fieldnames, 
        limit_page_length=20
    )
    
    return {
        "fields": fields,
        "records": records
    }


