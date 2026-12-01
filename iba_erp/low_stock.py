import frappe
from frappe.utils import flt


def _threshold(item_code, warehouse):
    rows = frappe.get_all(
        "Item Reorder",
        filters={"parent": item_code, "warehouse": ["in", [warehouse, ""]]},
        fields=["warehouse", "warehouse_reorder_level"],
        order_by="warehouse desc",
        limit=1,
    )
    if rows and flt(rows[0].warehouse_reorder_level) > 0:
        return flt(rows[0].warehouse_reorder_level)
    return flt(frappe.db.get_value("Item", item_code, "safety_stock") or 0)


def _recipients(company):
    users = set(frappe.get_all("Has Role",
        filters={"role": ["in", ["System Manager", "Stock Manager"]], "parenttype": "User"},
        pluck="parent"))
    users |= set(frappe.get_all("User Permission",
        filters={"allow": "Company", "for_value": company}, pluck="user"))
    enabled = set(frappe.get_all("User", filters={"enabled": 1}, pluck="name"))
    users.add("Administrator")
    return [u for u in users if u in enabled and u != "Guest"]


def on_sle(doc, method=None):
    try:
        if doc.is_cancelled or flt(doc.actual_qty) >= 0:
            return
        level = _threshold(doc.item_code, doc.warehouse)
        if level <= 0:
            return
        after = flt(doc.qty_after_transaction)
        before = after - flt(doc.actual_qty)
        if not (before > level and after <= level):
            return
        name = frappe.db.get_value("Item", doc.item_code, "item_name") or doc.item_code
        subject = f"Low stock: {name} in {doc.warehouse} is {after:g} (threshold {level:g})"
        for u in _recipients(doc.company):
            frappe.get_doc({
                "doctype": "Notification Log", "for_user": u, "type": "Alert",
                "subject": subject, "document_type": "Item", "document_name": doc.item_code,
            }).insert(ignore_permissions=True)
            frappe.publish_realtime("iba_low_stock",
                {"item": doc.item_code, "item_name": name, "warehouse": doc.warehouse,
                 "qty": after, "threshold": level}, user=u, after_commit=True)
    except Exception:
        frappe.log_error(title="IBA low stock notify", message=frappe.get_traceback())


def test_fire():
    r = frappe.get_all("Item Reorder", filters={"warehouse": ["!=", ""]},
        fields=["parent", "warehouse", "warehouse_reorder_level"], limit=1)
    if not r:
        print("No warehouse-wise reorder level found. Set one on an Item first.")
        return
    r = r[0]
    lvl = flt(r.warehouse_reorder_level)
    on_sle(frappe._dict(item_code=r.parent, warehouse=r.warehouse,
        company=frappe.db.get_value("Warehouse", r.warehouse, "company"),
        is_cancelled=0, actual_qty=-1, qty_after_transaction=lvl))
    frappe.db.commit()
    print("Fired for", r.parent, r.warehouse, "threshold", lvl)
