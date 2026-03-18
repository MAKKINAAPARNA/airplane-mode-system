import frappe
from frappe.query_builder import DocType
from frappe.query_builder.functions import Sum, Coalesce
 
def execute(filters=None):
    Airline = DocType("Airline")
    Airplane = DocType("Airplane")
    Flight = DocType("Airplane Flight")
    Ticket = DocType("Airplane Ticket")
 
    data = (
        frappe.qb.from_(Airline)
        .left_join(Airplane).on(Airplane.airline == Airline.name)         # Airplane belongs to Airline
        .left_join(Flight).on(Flight.airplane == Airplane.name)           # Flight belongs to Airplane
        .left_join(Ticket).on(Ticket.flight == Flight.name)               # Ticket belongs to Flight
        .select(
            Airline.name.as_("airline"),
            Coalesce(Sum(Ticket.total_amount), 0).as_("revenue")
        )
        .where((Ticket.docstatus == 1) | (Ticket.name.isnull()))
        .groupby(Airline.name)
        .orderby(Coalesce(Sum(Ticket.total_amount), 0), order=frappe.qb.desc)
        .run(as_dict=True)
    )
 
    columns = [
        {"label": "Airline", "fieldname": "airline", "fieldtype": "Link", "options": "Airline", "width": 200},
        {"label": "Revenue", "fieldname": "revenue", "fieldtype": "Currency", "width": 160},
    ]
 
    total_revenue = sum(row["revenue"] for row in data)
    summary = [
        {"value": total_revenue, "indicator": "green", "label": "Total Revenue", "datatype": "Currency"},
    ]
 
    chart = {
        "type": "donut",
        "data": {
            "labels": [row["airline"] for row in data],
            "datasets": [{"values": [row["revenue"] for row in data]}]
        }
    }
 
    data.append({"airline": "TOTAL", "revenue": total_revenue})
 
    return columns, data, None, chart, summary


    # import frappe

# def execute(filters=None):
#     # 1. Get all airlines, to include airlines with zero revenue
#     airlines = frappe.get_all("Airline", fields=["name"])


#     # 2. Get revenue for submitted and boarded tickets
#     # Make sure field names ('status', 'total_amount', 'airline') match your DocType!
#     results = frappe.db.sql("""
#         SELECT airline, SUM(total_amount) AS revenue
#         FROM `tabAirplane Ticket`
#         WHERE docstatus = 1 AND status = 'Boarded'
#         GROUP BY airline
#     """, as_dict=1)

#     airline_revenue = {r["airline"]: r["revenue"] or 0 for r in results}

#     # 3. Compose table rows, including zero-revenue airlines, compute total
#     data = []
#     total_revenue = 0
#     for airline in airlines:
#         revenue = airline_revenue.get(airline["name"], 0)
#         data.append([airline["name"], revenue])
#         total_revenue += revenue

#     data.append(["Total", total_revenue])

#     columns = [
#         {"label": "Airline", "fieldname": "airline", "fieldtype": "Link", "options": "Airline", "width": 180},
#         {"label": "Revenue", "fieldname": "revenue", "fieldtype": "Currency", "width": 150},
#     ]

#     chart = {
#         "data": {
#             "labels": [row[0] for row in data if row[0] != "Total"],
#             "datasets": [{"values": [row[1] for row in data if row[0] != "Total"]}]
#         },
#         "type": "donut"
#     }

#     summary = [{"label": "Total Revenue", "value": total_revenue, "indicator": "Green"}]

#     return columns, data, None, chart, summary