# Copyright (c) 2025, aparna and contributors
# For license information, please see license.txt

import frappe
from frappe.website.website_generator import WebsiteGenerator


class AirplaneFlight(WebsiteGenerator):
    def before_save(self):
        self.route = f"flights/{self.name}"

    
    def on_submit(self):
        self.status = "Completed"
        self.db_update()  # Save the updated status immediately
        frappe.msgprint(f"Airplane Flight {self.name} marked as Completed.")

    