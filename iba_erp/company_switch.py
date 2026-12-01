import frappe


@frappe.whitelist()
def get_companies():
    return frappe.get_list("Company", pluck="name", order_by="name")


@frappe.whitelist()
def set_company(company):
    if company not in frappe.get_list("Company", pluck="name"):
        frappe.throw("You are not allowed to use this company")
    frappe.defaults.set_user_default("Company", company)
    frappe.clear_cache(user=frappe.session.user)
    return company
