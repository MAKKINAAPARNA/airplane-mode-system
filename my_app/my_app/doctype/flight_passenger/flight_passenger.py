# Copyright (c) 2025, aparna and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class FlightPassenger(Document):
	def auto_name(self):
		# Set the title (name field) of the document to Full Name
		if self.first_name and self.last_name:
			self.name = f"{self.first_name} {self.last_name}".strip()
		elif self.first_name:
			self.name = self.first_name.strip()
		else:
			self.name = frappe.generate_hash(length=10)

	def before_save(self):
		# Safely handle missing last_name to avoid "None" appearing
		first = self.first_name or ""
		last = self.last_name or ""
		self.full_name = f"{first} {last}".strip()

