import frappe
from frappe.utils.background_jobs import enqueue

def trigger_background_job():
    #enqueue the background job
    enqueue(run_background_task,queue='default',timeout=400)
    return "Background job has been triggered"

def run_background_task():
    print("Running background job...")
    frappe.msgprint("Background job running in worker")