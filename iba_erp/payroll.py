import frappe
from frappe.utils import flt


def _paid(employee, month, year):
    r = frappe.db.sql(
        "SELECT COALESCE(SUM(amount), 0) FROM `tabIBA Salary Payment` "
        "WHERE docstatus = 1 AND employee = %s AND salary_month = %s AND salary_year = %s",
        (employee, month, year))
    return flt(r[0][0])


def _salary_account(company):
    abbr = frappe.db.get_value("Company", company, "abbr")
    name = "Salary - " + abbr
    if frappe.db.exists("Account", name):
        return name
    parent = frappe.db.get_value("Account", {"company": company, "account_name": "Indirect Expenses"}, "name")
    acc = frappe.get_doc({"doctype": "Account", "account_name": "Salary", "company": company,
        "parent_account": parent, "is_group": 0, "root_type": "Expense"})
    acc.insert(ignore_permissions=True)
    return acc.name


@frappe.whitelist()
def pay_salary(employee, salary_month, salary_year, amount, payment_date, payment_account, note=None):
    frappe.has_permission("IBA Salary Payment", "create", throw=True)
    doc = frappe.get_doc({"doctype": "IBA Salary Payment", "employee": employee,
        "salary_month": salary_month, "salary_year": int(salary_year), "amount": flt(amount),
        "payment_date": payment_date, "payment_account": payment_account, "note": note})
    doc.insert()
    doc.submit()
    return doc.name


def before_submit(doc, method=None):
    if flt(doc.amount) <= 0:
        frappe.throw("Amount must be greater than zero")
    emp = frappe.db.get_value("IBA Employee", doc.employee, ["monthly_salary", "company"], as_dict=1)
    if frappe.db.get_value("Account", doc.payment_account, "company") != emp.company:
        frappe.throw("Payment account does not belong to the employee's company")
    remaining = flt(emp.monthly_salary) - _paid(doc.employee, doc.salary_month, doc.salary_year)
    if flt(doc.amount) > remaining + 0.005:
        frappe.throw("Amount {0} is more than the remaining salary {1} for {2} {3}".format(
            flt(doc.amount), remaining, doc.salary_month, doc.salary_year))


def on_submit(doc, method=None):
    cc = frappe.db.get_value("Company", doc.company, "cost_center")
    je = frappe.get_doc({"doctype": "Journal Entry", "voucher_type": "Journal Entry",
        "company": doc.company, "posting_date": doc.payment_date,
        "user_remark": "Salary - {0} - {1} {2}".format(doc.employee_name, doc.salary_month, doc.salary_year),
        "accounts": [
            {"account": _salary_account(doc.company), "debit_in_account_currency": doc.amount, "cost_center": cc},
            {"account": doc.payment_account, "credit_in_account_currency": doc.amount}]})
    je.insert(ignore_permissions=True)
    je.submit()
    frappe.db.set_value("IBA Salary Payment", doc.name, "journal_entry", je.name, update_modified=False)


def on_cancel(doc, method=None):
    if doc.journal_entry and frappe.db.get_value("Journal Entry", doc.journal_entry, "docstatus") == 1:
        frappe.get_doc("Journal Entry", doc.journal_entry).cancel()
