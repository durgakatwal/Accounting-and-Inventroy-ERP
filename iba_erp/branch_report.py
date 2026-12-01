import frappe

BR = "coalesce(je.custom_branch, pe.warehouse, si.w)"

JOINS = """
    left join `tabJournal Entry` je on gle.voucher_type = 'Journal Entry' and je.name = gle.voucher_no
    left join `tabPayment Entry` pe on gle.voucher_type = 'Payment Entry' and pe.name = gle.voucher_no
    left join (select parent, min(warehouse) as w from `tabSales Invoice Item` group by parent) si
        on gle.voucher_type = 'Sales Invoice' and si.parent = gle.voucher_no"""

COND = """if branch:
    conditions += " and %s = %%(branch)s"
    values["branch"] = branch

""" % BR

EDITS = [
    ('to_date = filters.get("to_date")\n', 'to_date = filters.get("to_date")\nbranch = filters.get("branch")\n'),
    ('amount_field = ', COND + 'amount_field = '),
    ('gle.remarks\n    from `tabGL Entry` gle\n    inner join `tabAccount` acc on acc.name = gle.account',
     'gle.remarks, ' + BR + ' as branch\n    from `tabGL Entry` gle\n    inner join `tabAccount` acc on acc.name = gle.account' + JOINS),
    ('{"label": "Remarks", "fieldname": "remarks", "fieldtype": "Data", "width": 250},\n]',
     '{"label": "Remarks", "fieldname": "remarks", "fieldtype": "Data", "width": 250},\n    {"label": "Branch", "fieldname": "branch", "fieldtype": "Data", "width": 170},\n]'),
    ('"remarks": r.remarks or ""\n    })', '"remarks": r.remarks or "",\n        "branch": r.branch or ""\n    })'),
    ('"amount": total, "remarks": ""})', '"amount": total, "remarks": "", "branch": ""})'),
]


def patch_script(s):
    if 'branch = filters.get("branch")' in s:
        return None, "already patched"
    for old, new in EDITS:
        if s.count(old) != 1:
            return None, "could not find exactly once: " + old[:40].replace("\n", " ")
        s = s.replace(old, new)
    return s, "ok"


def run():
    for name in ("IBA Income Details", "IBA Expense Details"):
        doc = frappe.get_doc("Report", name)
        new, msg = patch_script(doc.report_script)
        print(name, "->", msg)
        if new is None:
            continue
        doc.report_script = new
        if not [f for f in doc.filters if f.fieldname == "branch"]:
            doc.append("filters", {"label": "Branch", "fieldname": "branch", "fieldtype": "Link",
                                   "options": "Warehouse", "mandatory": 0})
        doc.save(ignore_permissions=True)
    frappe.db.commit()
    frappe.clear_cache()
    print("done")
