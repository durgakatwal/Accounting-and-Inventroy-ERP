import frappe

SCRIPT = r'''
today = frappe.utils.today()
days = {"1 Week": 7, "1 Month": 30, "2 Months": 60, "3 Months": 90}
period = filters.get("period") or "1 Month"
limit_date = frappe.utils.add_days(today, days.get(period, 30))
cond = ""
params = {"limit_date": limit_date}
if filters.get("company"):
    cond = cond + " AND sbb.company = %(company)s"
    params["company"] = filters.get("company")
if filters.get("warehouse"):
    cond = cond + " AND sbe.warehouse = %(warehouse)s"
    params["warehouse"] = filters.get("warehouse")
rows = frappe.db.sql("""
    SELECT b.item AS item_code, i.item_name, sbe.warehouse, b.name AS batch_no,
           b.expiry_date, SUM(sbe.qty) AS qty, DATEDIFF(b.expiry_date, CURDATE()) AS days_left
    FROM `tabSerial and Batch Entry` sbe
    JOIN `tabSerial and Batch Bundle` sbb ON sbb.name = sbe.parent
    JOIN `tabBatch` b ON b.name = sbe.batch_no
    JOIN `tabItem` i ON i.name = b.item
    WHERE sbb.docstatus = 1 AND sbb.is_cancelled = 0
      AND b.expiry_date IS NOT NULL AND b.expiry_date <= %(limit_date)s
""" + cond + """
    GROUP BY b.name, sbe.warehouse
    HAVING SUM(sbe.qty) > 0
    ORDER BY b.expiry_date, i.item_name
""", params, as_dict=1)
columns = [
    {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 130},
    {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 180},
    {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 150},
    {"label": "Batch", "fieldname": "batch_no", "fieldtype": "Link", "options": "Batch", "width": 160},
    {"label": "Expiry Date", "fieldname": "expiry_date", "fieldtype": "Date", "width": 110},
    {"label": "Days Left", "fieldname": "days_left", "fieldtype": "Int", "width": 90},
    {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 90},
    {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 90},
]
result = []
for r in rows:
    status = "Expiring"
    if r.days_left < 0:
        status = "Expired"
    result.append({"item_code": r.item_code, "item_name": r.item_name, "warehouse": r.warehouse,
        "batch_no": r.batch_no, "expiry_date": r.expiry_date, "days_left": r.days_left,
        "qty": r.qty, "status": status})
'''


def create():
    name = "IBA Item Expiry Report"
    if frappe.db.exists("Report", name):
        frappe.delete_doc("Report", name, force=1, ignore_permissions=True)
    r = frappe.new_doc("Report")
    r.report_name = name
    r.ref_doctype = "Batch"
    r.report_type = "Script Report"
    r.is_standard = "No"
    r.module = "Stock"
    r.report_script = SCRIPT
    for role in ("System Manager", "Stock Manager", "Stock User", "Accounts User"):
        r.append("roles", {"role": role})
    r.append("filters", {"label": "Expiring Within", "fieldname": "period", "fieldtype": "Select",
        "options": "1 Week\n1 Month\n2 Months\n3 Months", "default": "1 Month", "mandatory": 1})
    r.append("filters", {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company"})
    r.append("filters", {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse"})
    cols = [("Item", "item_code", "Link", "Item", 130), ("Item Name", "item_name", "Data", "", 180),
        ("Warehouse", "warehouse", "Link", "Warehouse", 150), ("Batch", "batch_no", "Link", "Batch", 160),
        ("Expiry Date", "expiry_date", "Date", "", 110), ("Days Left", "days_left", "Int", "", 90),
        ("Qty", "qty", "Float", "", 90), ("Status", "status", "Data", "", 90)]
    for c in cols:
        r.append("columns", {"label": c[0], "fieldname": c[1], "fieldtype": c[2], "options": c[3], "width": c[4]})
    r.insert(ignore_permissions=True)

    sb = frappe.get_doc("Workspace Sidebar", "IBA Reports")
    pos = None
    for i, row in enumerate(sb.items):
        if row.link_to == "IBA Item Stock Report" or row.label == "Item Stock Report":
            pos = i
    new = sb.append("items", {"label": "Item Expiry Report", "type": "Link", "link_type": "Report",
        "link_to": name, "child": 1})
    if pos is not None:
        sb.items.remove(new)
        sb.items.insert(pos + 1, new)
    for i, row in enumerate(sb.items, 1):
        row.idx = i
    sb.save(ignore_permissions=True)
    frappe.db.commit()
    print("created; sidebar position:", pos)
