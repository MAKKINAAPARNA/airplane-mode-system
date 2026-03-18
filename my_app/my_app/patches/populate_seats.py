# import random
# import frappe

# def generate_seat():
#     rand_int = random.randint(1, 99)
#     rand_letter = random.choice(['A', 'B', 'C', 'D', 'E'])
#     return f"{rand_int}{rand_letter}"

# def execute():
#     tickets = frappe.get_all('Airplane Ticket', filters={'seat': ['is', 'not set']}, fields=['name'])

#     for ticket in tickets:
#         seat = generate_seat()
#         frappe.db.set_value('Airplane Ticket', ticket.name, 'seat', seat)

#     frappe.db.commit()
#     frappe.msgprint(f"Populated seat for {len(tickets)} Airplane Tickets.")
import frappe

def execute():
    # Fetch all existing Airplane Ticket documents
    tickets = frappe.get_all("Airplane Ticket", fields=["name", "flight", "seat"])

    for ticket in tickets:
        # Skip if seat is already assigned
        if ticket.get("seat"):
            continue

        # Example logic: Assign seat based on ticket name or some rule
        # (You can modify this rule as per your earlier task)
        seat_number = f"{len(ticket.name) % 30 + 1}A"  # Example pattern

        # Update the document
        frappe.db.set_value("Airplane Ticket", ticket.name, "seat", seat_number)

    frappe.db.commit()
    frappe.logger().info("✅ Populated seat field for all Airplane Ticket documents")

