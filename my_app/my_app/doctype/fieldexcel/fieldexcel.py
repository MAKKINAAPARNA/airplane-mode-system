# Copyright (c) 2026, aparna and contributors
# For license information, please see license.txt

# import frappe
# from frappe.model.document import Document
# import frappe
# import os
# from frappe import _


# class fieldexcel(Document):
#     pass


# @frappe.whitelist()
# def import_fields_from_server_file():
#     doctype_name = "fieldexcel"

#     if not frappe.has_permission("DocType", "write"):
#         frappe.throw(_("No permission to modify DocType"))

#     # Absolute path of Excel file
#     file_path = "/home/aparna/frappe_bench/sites/tech.bulls/public/files/Book1.xlsx"

#     if not os.path.exists(file_path):
#         frappe.throw(_("Excel file not found at: {0}").format(file_path))

#     # Read Excel
#     import pandas as pd
#     df = pd.read_excel(file_path)

#     headers = list(df.columns)
#     sample_data = df.head(5).values.tolist()

#     dt = frappe.get_doc("DocType", doctype_name)

#     for col_idx, header in enumerate(headers):
#         if not header:
#             continue

#         #  Prefix fieldname to avoid restricted names
#         fieldname = f"excel_{frappe.scrub(header)}"

#         # Skip if field already exists
#         if frappe.db.exists(
#             "DocField",
#             {"parent": doctype_name, "fieldname": fieldname}
#         ):
#             continue

#         fieldtype = _detect_field_type(sample_data, col_idx)

#         dt.append("fields", {
#             "label": header,
#             "fieldname": fieldname,
#             "fieldtype": fieldtype,
#         })

#     dt.save(ignore_permissions=True)
#     frappe.db.commit()

#     return {"status": "ok"}


# def _detect_field_type(sample_rows, col_idx):
#     """
#     Detect field type safely from Excel samples
#     """

#     samples = []
#     for row in sample_rows:
#         if len(row) > col_idx and row[col_idx] not in (None, ""):
#             samples.append(row[col_idx])

#     if not samples:
#         return "Data"

#     # ---------------- Numeric detection ----------------
#     numeric_count = 0
#     has_decimal = False

#     for s in samples:
#         try:
#             val = float(s)
#             numeric_count += 1
#             if isinstance(s, float) and not s.is_integer():
#                 has_decimal = True
#         except Exception:
#             pass

#     if numeric_count >= max(1, len(samples) * 0.8):
#         return "Float" if has_decimal else "Int"

#     # ---------------- Date detection (SAFE) ----------------
#     from datetime import date, datetime

#     date_count = 0
#     for s in samples:
#         if isinstance(s, (date, datetime)):
#             date_count += 1

#     if date_count >= max(1, len(samples) * 0.8):
#         return "Date"

#     # ---------------- Default ----------------
#     return "Data"

from frappe.model.document import Document
import frappe
import os
from frappe import _
import pandas as pd
from datetime import date, datetime


class fieldexcel(Document):
    # def autoname(self):
    #     self.name = self.field_name
    pass


@frappe.whitelist()
def import_fields_from_server_file():
    doctype_name = "fieldexcel"

    if not frappe.has_permission("DocType", "write"):
        frappe.throw(_("No permission to modify DocType"))

    file_path = "/home/aparna/frappe_bench/sites/tech.bulls/public/files/Book1.xlsx"

    if not os.path.exists(file_path):
        frappe.throw(_("Excel file not found at: {0}").format(file_path))

    df = pd.read_excel(file_path)

    if df.empty:
        frappe.throw(_("Excel file is empty"))

    headers = list(df.columns)

    # ---------------- STEP 1: CREATE FIELDS ----------------
    dt = frappe.get_doc("DocType", doctype_name)
    field_map = {}

    for header in headers:
        if not header:
            continue

        fieldname = f"excel_{frappe.scrub(header)}"
        field_map[header] = fieldname

        if frappe.db.exists(
            "DocField",
            {"parent": doctype_name, "fieldname": fieldname}
        ):
            continue

        fieldtype = detect_field_type(header, df[header])

        dt.append("fields", {
            "label": header,
            "fieldname": fieldname,
            "fieldtype": fieldtype,
        })

    dt.save(ignore_permissions=True)
    frappe.db.commit()

    # ---------------- STEP 2: INSERT DATA ----------------
    for _, row in df.iterrows():
        doc = frappe.new_doc(doctype_name)

        for header in headers:
            fieldname = field_map.get(header)
            if not fieldname:
                continue

            value = row.get(header)

            if pd.isna(value):
                value = None
            else:
                # Force phone numbers to string
                if "phone" in header.lower() or "mobile" in header.lower():
                    value = str(value).split(".")[0]

            doc.set(fieldname, value)

        doc.insert(ignore_permissions=True)

    frappe.db.commit()

    return {
        "status": "success",
        "rows_imported": len(df)
    }


def detect_field_type(header, series):
    """
    Detect field type from Excel values
    """

    header_lower = header.lower()

    # -------- FORCE STRING FOR PHONE --------
    if any(k in header_lower for k in ["phone", "mobile", "contact"]):
        return "Data"

    values = series.dropna().tolist()

    if not values:
        return "Data"

    # -------- Numeric detection --------
    numeric_count = 0
    has_decimal = False

    for v in values:
        try:
            val = float(v)
            numeric_count += 1
            if isinstance(v, float) and not v.is_integer():
                has_decimal = True
        except Exception:
            pass

    if numeric_count >= len(values) * 0.8:
        return "Float" if has_decimal else "Int"

    # -------- Date detection --------
    date_count = sum(
        1 for v in values if isinstance(v, (date, datetime))
    )

    if date_count >= len(values) * 0.8:
        return "Date"

    return "Data"
