import frappe
from frappe.utils import flt, nowdate


@frappe.whitelist()
def get_earliest_batch(item_code, warehouse=None):
    it = frappe.db.get_value("Item", item_code, ["has_batch_no"], as_dict=1)
    if not it or not it.has_batch_no:
        return {}
    try:
        from erpnext.stock.doctype.batch.batch import get_batch_qty
        rows = get_batch_qty(item_code=item_code, warehouse=warehouse) or []
    except Exception:
        rows = frappe.get_all("Batch", filters={"item": item_code, "batch_qty": [">", 0]},
            fields=["name as batch_no", "batch_qty as qty"])
    today = nowdate()
    best = None
    for r in rows:
        if flt(r.get("qty")) <= 0:
            continue
        exp = frappe.db.get_value("Batch", r.get("batch_no"), "expiry_date")
        if exp and str(exp) < today:
            continue
        key = (exp is None, str(exp or ""))
        if best is None or key < best[0]:
            best = (key, r.get("batch_no"), flt(r.get("qty")), str(exp or ""))
    if not best:
        return {"has_batch_no": 1}
    return {"has_batch_no": 1, "batch_no": best[1], "qty": best[2], "expiry_date": best[3]}
