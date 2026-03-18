import frappe

def get_context(context):
    """Dashboard page context"""

    # Check login
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=/my_dashboard"
        raise frappe.Redirect

    # Get user info
    user = frappe.session.user
    user_doc = frappe.get_doc("User", user)
    context.user_fullname = user_doc.full_name or user.split("@")[0]

    # Get statistics
    context.stats = get_stats()

    # Get chart data
    context.chart_data = get_chart_data()

    context.no_cache = 1
    return context


def get_stats():
    """Get dashboard statistics"""
    return {
        "total_users": frappe.db.count("User", {"enabled": 1}) or 0,
        "total_employees": frappe.db.count("Employee", {"status": "Active"}) or 0,
        "open_tasks": frappe.db.count("ToDo", {"status": "Open"}) or 0,
        "total_customers": frappe.db.count("Customer") or 0
    }


def get_chart_data():
    """Get data for charts"""
    # Monthly counts (simplified)
    return {
        "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
        "data": [10, 15, 8, 22, 18, 25]
    }