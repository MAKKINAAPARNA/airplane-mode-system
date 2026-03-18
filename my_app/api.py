import frappe

@frappe.whitelist()
def get_stats():
    """API endpoint to get dashboard stats"""
    return {
        "total_users": frappe.db.count("User", {"enabled": 1}) or 0,
        "total_employees": frappe.db.count("Employee", {"status": "Active"}) or 0,
        "open_tasks": frappe.db.count("ToDo", {"status": "Open"}) or 0,
        "total_customers": frappe.db.count("Customer") or 0
    }

@frappe.whitelist()
def get_chart_data():
    """API endpoint to get chart data"""
    # Add your logic here
    return {
        "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
        "data": [11, 13, 8, 22, 18, 25]
    }

@frappe.whitelist()
def chat_with_ai(message, session_id):

    session = frappe.get_doc("Chat Session", session_id)
    message = message.lower().strip()

    # ✈️ Flight Search
    if "flight" in message and "from" in message and "to" in message:
        try:
            parts = message.split()
            source = parts[parts.index("from") + 1].upper()
            destination = parts[parts.index("to") + 1].upper()

            session.last_intent = "flight_search"
            session.last_source = source
            session.last_destination = destination
            session.save(ignore_permissions=True)

            return f"Here are available flights from {source} to {destination} ✈️"

        except:
            return "Please use format: flights from BLR to BOM"

    # 🎟 Booking
    if "book" in message:
        if session.last_source and session.last_destination:
            return f"Do you want to book flight from {session.last_source} to {session.last_destination}? Please confirm."
        else:
            return "Please search for flights first."


    