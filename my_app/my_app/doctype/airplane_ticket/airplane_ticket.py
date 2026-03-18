# Copyright (c) 2025, aparna and contributors
# For license information, please see license.txt

# import frappe
# from frappe.model.document import Document

# class AirplaneTicket(Document):
#     pass
# import frappe
# from frappe.model.document import Document

# class AirplaneTicket(Document):
#     def validate(self):
#         self.remove_duplicate_addons()

#     def remove_duplicate_addons(self):
#         seen = set()
#         unique_rows = []

#         for row in self.add_ons:
#             if row.item not in seen:
#                 seen.add(row.item)
#                 unique_rows.append(row)

#         if len(unique_rows) < len(self.add_ons):
#             # frappe.show_alert({
#             #     "message": "Duplicate add-ons were removed automatically.",
#             #     "indicator": "red"
#             # }, 6000)
#             frappe.msgprint("Duplicate add-ons were removed automatically.")

#         self.add_ons = unique_rows


import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime
import random


# =========================================================
# Airplane Ticket DocType
# =========================================================


class AirplaneTicket(Document):
    def validate(self):
        self.remove_duplicate_addons()
        self.calculate_total_amount()

        airplane_flight_doc = frappe.get_doc("Airplane Flight", self.flight)
        airplane_name = airplane_flight_doc.airplane
        airplane_capacity = frappe.db.get_value("Airplane", airplane_name, "capacity")

        total_tickets = frappe.db.count(
            "Airplane Ticket",
            filters={
                "flight": self.flight,
                "status": ["in", ["Booked", "Boarded"]],
            },
        )

        if airplane_capacity is None:
            frappe.throw("Airplane capacity not set.")

        if total_tickets >= airplane_capacity:
            frappe.throw(f"Cannot book ticket. Capacity {airplane_capacity} reached.")

    def before_insert(self):
        rand_int = random.randint(1, 99)
        rand_letter = random.choice(["A", "B", "C", "D", "E"])
        self.seat = f"{rand_int}{rand_letter}"

    def remove_duplicate_addons(self):
        seen = set()
        unique = []

        for row in self.add_ons:
            if row.item not in seen:
                seen.add(row.item)
                unique.append(row)

        self.add_ons = unique

    def calculate_total_amount(self):
        total_addons = sum((row.amount or 0) for row in (self.add_ons or []))
        self.total_amount = (self.flight_price or 0) + total_addons


# =========================================================
# Chatbot Smart Logic
# =========================================================


def generate_smart_reply(message: str, session_name: str):
    message_clean = (message or "").strip()
    message_lower = message_clean.lower()

    if not message_clean:
        return "Please type something."

    session = frappe.get_doc("Chat Session", session_name)

    for field, default in [
        ("last_source", ""),
        ("last_destination", ""),
        ("pending_booking", 0),
    ]:
        if not hasattr(session, field):
            setattr(session, field, default)

    # 1️⃣ HOW TO BOOK HELP
    if message_lower.startswith("how to book"):
        return (
            "To book a flight using the chatbot:\n"
            "1. Search flights: flights from BLR to BOM\n"
            "2. Type: book\n"
            "3. Type: yes (you will get the New Ticket link)\n\n"
            "Manual booking flow:\n"
            "1. Open: http://localhost:8000/app/airplane-ticket/new-airplane-ticket\n"
            "2. Select Flight and Passenger\n"
            "3. Check departure details and price\n"
            "4. Set Status to Booked and Save"
        )

    # 2️⃣ FLIGHT SEARCH (specific route)
    if "flights from" in message_lower and "to" in message_lower:
        try:
            after_from = message_lower.split("flights from", 1)[1].strip()
            src_code = after_from.split("to", 1)[0].strip().upper()
            dest_code = after_from.split("to", 1)[1].strip().upper()

            session.last_source = src_code
            session.last_destination = dest_code
            session.pending_booking = 0
            session.save(ignore_permissions=True)

            flights = tool_get_flights(src_code, dest_code)

            if not flights:
                return f"No scheduled flights from {src_code} to {dest_code}."

            lines = []
            for f in flights:
                availability = tool_get_flight_availability(f["name"])
                lines.append(
                    f"• {f['name']} on {f['date_of_departure']} "
                    f"at {f['time_of_departure']} "
                    f"(Duration {f['duration']}) - {availability}"
                )

            return f"Flights from {src_code} to {dest_code}:\n" + "\n".join(lines)

        except Exception:
            return "Please ask like: flights from BLR to BOM"

    # 3️⃣ BOOK COMMAND
    if message_lower == "book":
        if session.last_source and session.last_destination:
            session.pending_booking = 1
            session.save(ignore_permissions=True)

            return (
                f"Do you want to book flight from "
                f"{session.last_source} to {session.last_destination}? "
                f"(yes / no)"
            )

        return "Please search flights first."

    # 4️⃣ CONFIRM BOOKING – JUST GIVE LINK
    if message_lower == "yes":
        if getattr(session, "pending_booking", 0):
            session.pending_booking = 0
            session.save(ignore_permissions=True)

            new_ticket_url = (
                "http://localhost:8000/app/airplane-ticket/new-airplane-ticket"
            )

            return (
                "You can book your ticket from this link:\n"
                f"{new_ticket_url}"
            )

        return "There is no pending booking to confirm."

    # 5️⃣ CANCEL BOOKING
    if message_lower == "no":
        if getattr(session, "pending_booking", 0):
            session.pending_booking = 0
            session.save(ignore_permissions=True)
            return "Booking cancelled."

        return "Nothing to cancel."

    # 6️⃣ TICKET STATUS

    # Case A: "ticket status <ticket-name>"
    if message_lower.startswith("ticket status "):
        parts = message_clean.split(" ", 2)
        if len(parts) >= 3:
            ticket_name = parts[2].strip()
            return _reply_ticket_status(ticket_name)
        return (
            "Please enter your Airplane Ticket record name.\n"
            "Example: AIRT-0001"
        )

    # Case B: "ticket status"
    if message_lower.strip() == "ticket status":
        return (
            "Please enter your Airplane Ticket record name.\n"
            "Example: AIRT-0001"
        )

    # Case C: message looks like a ticket name
    if "ticket" not in message_lower and "status" not in message_lower and "-" in message_clean:
        response = _reply_ticket_status(message_clean)
        if not response.startswith("Ticket not found"):
            return response

    # 7️⃣ AIRPLANE TICKETS AVAILABLE (all flights grouped)
    if message_lower.strip() in [
        "airplane tickets available",
        "all flights",
        "available flights",
        "flights available",
    ]:
        grouped = tool_get_all_flights_grouped()
        if not grouped:
            return "No scheduled flights found."

        lines = []
        for (src, dest), flights in grouped.items():
            lines.append(f"Flights from {src} to {dest}:")
            if not flights:
                lines.append("  (no flights)")
            else:
                for f in flights:
                    availability = tool_get_flight_availability(f["name"])
                    lines.append(
                        f"  • {f['name']} on {f['date_of_departure']} "
                        f"at {f['time_of_departure']} "
                        f"(Duration {f['duration']}) - {availability}"
                    )
            lines.append("")

        return "\n".join(lines).strip()

    # 8️⃣ AVAILABLE AIRPLANE TICKETS (all ticket docs grouped)
    if message_lower.strip() in [
        "available airplane tickets",
        "all tickets",
        "available tickets",
        "tickets available",
    ]:
        ticket_text = list_all_airplane_tickets_grouped()
        return ticket_text or "No Airplane Ticket records found."

    # DEFAULT
    return (
        "I can help you with:\n"
        "• Flight search (example: flights from BLR to BOM)\n"
        "• Booking (type: book after searching flights)\n"
        "• Ticket status (example: ticket status Air India-...-00069)\n"
        "• How to book guide (type: how to book ticket)\n"
        "• All flights (type: all flights / airplane tickets available)\n"
        "• All tickets (type: all tickets / available airplane tickets)"
    )


def _reply_ticket_status(ticket_name: str) -> str:
    result = tool_get_ticket_status(ticket_name)
    if "error" in result:
        return "Ticket not found. Please check the ticket name."
    return (
        f"Ticket {result['ticket']} is '{result['status']}' "
        f"and seat is '{result['seat']}'."
    )


def list_all_airplane_tickets_grouped() -> str:
    """List all Airplane Ticket records grouped by flight and route."""
    tickets = frappe.get_all(
        "Airplane Ticket",
        fields=["name", "flight", "status", "seat"],
        limit=500,
    )
    if not tickets:
        return ""

    # preload flights to get source/destination codes
    flight_names = list({t["flight"] for t in tickets if t.get("flight")})
    flights = {}
    if flight_names:
        for f in frappe.get_all(
            "Airplane Flight",
            filters={"name": ["in", flight_names]},
            fields=[
                "name",
                "source_airport_code",
                "destination_airport_code",
            ],
        ):
            flights[f["name"]] = f

    grouped = {}  # key: (flight_name, src, dest) -> list of tickets
    for t in tickets:
        flight = flights.get(t["flight"]) or {}
        key = (
            t["flight"] or "UNKNOWN",
            flight.get("source_airport_code") or "UNKNOWN",
            flight.get("destination_airport_code") or "UNKNOWN",
        )
        grouped.setdefault(key, []).append(t)

    lines = []
    for (flight_name, src, dest), tlist in grouped.items():
        lines.append(f"Tickets for flight {flight_name} ({src} → {dest}):")
        for t in tlist:
            lines.append(
                f"  • {t['name']} – Status: {t['status']}, Seat: {t['seat']}"
            )
        lines.append("")

    return "\n".join(lines).strip()


# =========================================================
# API ENTRY
# =========================================================


@frappe.whitelist()
def ai_support_reply(message: str, session_id: str = None):
    if not session_id:
        session_id = "SESSION-" + frappe.generate_hash(length=8)

    session_name = frappe.db.get_value(
        "Chat Session",
        {"session_id": session_id},
        "name",
    )

    if not session_name:
        session = frappe.get_doc(
            {
                "doctype": "Chat Session",
                "session_id": session_id,
                "user": frappe.session.user,
                "started_on": now_datetime(),
            }
        )
        session.insert(ignore_permissions=True)
        session_name = session.name

    # Save user message
    frappe.get_doc(
        {
            "doctype": "Chat Message",
            "session": session_name,
            "sender": "User",
            "message": message,
            "timestamp": now_datetime(),
        }
    ).insert(ignore_permissions=True)

    reply = generate_smart_reply(message, session_name)

    # Save bot reply
    frappe.get_doc(
        {
            "doctype": "Chat Message",
            "session": session_name,
            "sender": "Bot",
            "message": reply,
            "timestamp": now_datetime(),
        }
    ).insert(ignore_permissions=True)

    return reply


# =========================================================
# TOOL FUNCTIONS
# =========================================================


@frappe.whitelist()
def tool_get_ticket_status(ticket_name: str):
    try:
        ticket = frappe.get_doc("Airplane Ticket", ticket_name)
        return {
            "ticket": ticket.name,
            "status": ticket.status,
            "seat": ticket.seat,
        }
    except frappe.DoesNotExistError:
        return {"error": "Ticket not found"}


@frappe.whitelist()
def tool_get_flights(source: str, destination: str):
    return frappe.get_all(
        "Airplane Flight",
        filters={
            "source_airport_code": source.upper(),
            "destination_airport_code": destination.upper(),
            "status": "Scheduled",
        },
        fields=[
            "name",
            "date_of_departure",
            "time_of_departure",
            "duration",
        ],
        limit=50,
    )


@frappe.whitelist()
def tool_get_all_flights_grouped():
    """Return all scheduled flights grouped by (source_code, destination_code)."""
    flights = frappe.get_all(
        "Airplane Flight",
        filters={"status": "Scheduled"},
        fields=[
            "name",
            "source_airport_code",
            "destination_airport_code",
            "date_of_departure",
            "time_of_departure",
            "duration",
        ],
        limit=500,
    )

    grouped = {}
    for f in flights:
        key = (
            f.get("source_airport_code") or "UNKNOWN",
            f.get("destination_airport_code") or "UNKNOWN",
        )
        grouped.setdefault(key, []).append(f)

    return grouped


def tool_get_flight_availability(flight_name: str) -> str:
    """Return 'Available' or 'Full' based on capacity vs booked tickets."""
    try:
        flight = frappe.get_doc("Airplane Flight", flight_name)
    except frappe.DoesNotExistError:
        return "Unknown"

    airplane_name = flight.airplane
    capacity = frappe.db.get_value("Airplane", airplane_name, "capacity") or 0

    booked = frappe.db.count(
        "Airplane Ticket",
        filters={
            "flight": flight_name,
            "status": ["in", ["Booked", "Boarded"]],
        },
    )

    if capacity and booked >= capacity:
        return f"Full ({booked}/{capacity})"
    elif capacity:
        return f"Available ({booked}/{capacity})"
    else:
        return f"Available ({booked}/?)"
