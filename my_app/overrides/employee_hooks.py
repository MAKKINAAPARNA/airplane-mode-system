import frappe

def validate_employee(doc, method):
    frappe.msgprint(f"Validating Employee: {doc.employee_name}")

def after_insert_employee(doc, method):
    frappe.msgprint(f"New Employee Created: {doc.employee_name}")