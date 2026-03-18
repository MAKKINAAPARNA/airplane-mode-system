import frappe


def execute():
    #set all airplane " audit_status" based on "initial_audit_completed" field
    airplanes = frappe.get_all("Airplane", fields=["name", "initial_audit_completed"])
    for airplane in airplanes:
        if airplane.initial_audit_completed:
            frappe.db.set_value("Airplane", airplane.name, "audit_status", "Completed",update_modified=False)
        else:
            frappe.db.set_value("Airplane", airplane.name, "audit_status", "Not started",update_modified=False)