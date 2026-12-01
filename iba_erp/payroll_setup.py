import frappe

MONTHS = "Baisakh\nJestha\nAshadh\nShrawan\nBhadra\nAshwin\nKartik\nMangsir\nPoush\nMagh\nFalgun\nChaitra"


def _perms(submit=False):
    out = []
    for role in ("System Manager", "Accounts Manager", "Accounts User"):
        p = {"role": role, "read": 1, "write": 1, "create": 1, "delete": 1 if role != "Accounts User" else 0,
             "report": 1, "export": 1, "print": 1}
        if submit:
            p["submit"] = 1
            p["cancel"] = 1 if role != "Accounts User" else 0
        out.append(p)
    return out


def make_doctypes():
    if not frappe.db.exists("DocType", "IBA Employee"):
        frappe.get_doc({"doctype": "DocType", "name": "IBA Employee", "module": "IBA ERP", "custom": 1,
            "autoname": "format:IEMP-{####}", "title_field": "employee_name", "sort_field": "creation",
            "sort_order": "DESC", "permissions": _perms(),
            "fields": [
                {"fieldname": "employee_name", "label": "Full Name", "fieldtype": "Data", "reqd": 1, "in_list_view": 1, "bold": 1},
                {"fieldname": "company", "label": "Company", "fieldtype": "Link", "options": "Company", "reqd": 1, "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "department", "label": "Department", "fieldtype": "Link", "options": "Department", "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "designation", "label": "Designation", "fieldtype": "Link", "options": "Designation", "in_list_view": 1},
                {"fieldname": "phone", "label": "Phone", "fieldtype": "Data"},
                {"fieldname": "joining_date", "label": "Joining Date", "fieldtype": "Date"},
                {"fieldname": "monthly_salary", "label": "Monthly Salary", "fieldtype": "Currency", "reqd": 1, "in_list_view": 1},
                {"fieldname": "status", "label": "Status", "fieldtype": "Select", "options": "Active\nInactive", "default": "Active", "in_standard_filter": 1},
            ]}).insert(ignore_permissions=True)
    if not frappe.db.exists("DocType", "IBA Salary Payment"):
        frappe.get_doc({"doctype": "DocType", "name": "IBA Salary Payment", "module": "IBA ERP", "custom": 1,
            "is_submittable": 1, "autoname": "format:SALPAY-{#####}", "sort_field": "creation",
            "sort_order": "DESC", "permissions": _perms(True),
            "fields": [
                {"fieldname": "employee", "label": "Employee", "fieldtype": "Link", "options": "IBA Employee", "reqd": 1, "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "employee_name", "label": "Employee Name", "fieldtype": "Data", "fetch_from": "employee.employee_name", "read_only": 1, "in_list_view": 1},
                {"fieldname": "company", "label": "Company", "fieldtype": "Link", "options": "Company", "fetch_from": "employee.company", "read_only": 1, "in_standard_filter": 1},
                {"fieldname": "salary_month", "label": "Salary Month (BS)", "fieldtype": "Select", "options": MONTHS, "reqd": 1, "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "salary_year", "label": "Salary Year (BS)", "fieldtype": "Int", "reqd": 1, "in_list_view": 1, "in_standard_filter": 1},
                {"fieldname": "amount", "label": "Amount", "fieldtype": "Currency", "reqd": 1, "in_list_view": 1},
                {"fieldname": "payment_date", "label": "Payment Date", "fieldtype": "Date", "reqd": 1, "default": "Today", "in_list_view": 1},
                {"fieldname": "payment_account", "label": "Paid From (Cash / Bank)", "fieldtype": "Link", "options": "Account", "reqd": 1,
                 "link_filters": "[[\"Account\",\"account_type\",\"in\",[\"Cash\",\"Bank\"]],[\"Account\",\"is_group\",\"=\",0]]"},
                {"fieldname": "note", "label": "Note", "fieldtype": "Small Text"},
                {"fieldname": "journal_entry", "label": "Journal Entry", "fieldtype": "Link", "options": "Journal Entry", "read_only": 1, "no_copy": 1},
                {"fieldname": "amended_from", "label": "Amended From", "fieldtype": "Link", "options": "IBA Salary Payment", "read_only": 1, "no_copy": 1, "print_hide": 1},
            ]}).insert(ignore_permissions=True)
    frappe.db.commit()
    print("doctypes ready")


STATUS_SCRIPT = r'''
month = filters.get("month")
year = frappe.utils.cint(filters.get("year"))
ef = {"status": "Active"}
if filters.get("company"):
    ef["company"] = filters.get("company")
emps = frappe.get_list("IBA Employee", filters=ef, order_by="employee_name asc",
    fields=["name", "employee_name", "company", "department", "designation", "monthly_salary"])
paid = {}
prow = frappe.db.sql("""SELECT employee, SUM(amount) AS paid, MAX(payment_date) AS last_date
    FROM `tabIBA Salary Payment` WHERE docstatus = 1 AND salary_month = %s AND salary_year = %s
    GROUP BY employee""", (month, year), as_dict=1)
for p in prow:
    paid[p.employee] = p
columns = [
    {"label": "#", "fieldname": "idx", "fieldtype": "Int", "width": 50},
    {"label": "Employee", "fieldname": "employee_name", "fieldtype": "Data", "width": 190},
    {"label": "Designation", "fieldname": "designation", "fieldtype": "Data", "width": 140},
    {"label": "Monthly Salary", "fieldname": "salary", "fieldtype": "Currency", "width": 120},
    {"label": "Paid", "fieldname": "paid", "fieldtype": "Currency", "width": 110},
    {"label": "Remaining", "fieldname": "remaining", "fieldtype": "Currency", "width": 120},
    {"label": "Progress", "fieldname": "progress", "fieldtype": "Data", "width": 150},
    {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 90},
    {"label": "Last Paid On", "fieldname": "last_paid", "fieldtype": "Date", "width": 110},
    {"label": "Action", "fieldname": "action", "fieldtype": "Data", "width": 80},
]
result = []
total = 0
total_paid = 0
n = 0
for e in emps:
    n = n + 1
    p = paid.get(e.name)
    paid_amt = 0
    last = None
    if p:
        paid_amt = frappe.utils.flt(p.paid)
        last = p.last_date
    sal = frappe.utils.flt(e.monthly_salary)
    remaining = sal - paid_amt
    if remaining < 0:
        remaining = 0
    status = "Unpaid"
    if paid_amt > 0:
        status = "Partial"
    if sal > 0 and paid_amt >= sal:
        status = "Paid"
    pct = 0
    if sal > 0:
        pct = int(paid_amt * 100 / sal)
    if pct > 100:
        pct = 100
    total = total + sal
    total_paid = total_paid + paid_amt
    result.append({"idx": n, "employee": e.name, "employee_name": e.employee_name, "company": e.company,
        "designation": e.designation, "salary": sal, "paid": paid_amt, "remaining": remaining,
        "progress": pct, "status": status, "last_paid": last, "action": ""})
summary = [
    {"value": total, "label": "Total Payroll", "datatype": "Currency", "indicator": "Blue"},
    {"value": total_paid, "label": "Paid This Month", "datatype": "Currency", "indicator": "Green"},
    {"value": total - total_paid, "label": "Pending", "datatype": "Currency", "indicator": "Red"},
    {"value": len(emps), "label": "Employees", "datatype": "Int", "indicator": "Orange"},
]
data = [columns, result, None, None, summary]
'''


STATUS_JS = r'''
const IBA_MONTHS = ["Baisakh","Jestha","Ashadh","Shrawan","Bhadra","Ashwin","Kartik","Mangsir","Poush","Magh","Falgun","Chaitra"];
function iba_bs_now() {
  const t = new Date(), m = t.getMonth() + 1, d = t.getDate();
  const idx = d >= 14 ? ((m - 4 + 12) % 12) : ((m - 5 + 12) % 12);
  const year = t.getFullYear() + ((m > 4 || (m === 4 && d >= 14)) ? 57 : 56);
  return { month: IBA_MONTHS[idx], year: year };
}
window.iba_pay = function (emp) {
  const rep = frappe.query_report;
  const row = rep.data.find((r) => r.employee === emp);
  const f = rep.get_filter_values();
  const d = new frappe.ui.Dialog({
    title: __("Pay {0} - {1} {2}", [row.employee_name, f.month, f.year]),
    fields: [
      { fieldname: "amount", label: __("Amount"), fieldtype: "Currency", reqd: 1, default: row.remaining },
      { fieldname: "payment_date", label: __("Date"), fieldtype: "Date", reqd: 1, default: frappe.datetime.get_today() },
      { fieldname: "payment_account", label: __("Paid From (Cash / Bank)"), fieldtype: "Link", options: "Account", reqd: 1,
        get_query: () => ({ filters: { company: row.company, account_type: ["in", ["Cash", "Bank"]], is_group: 0 } }) },
      { fieldname: "note", label: __("Note"), fieldtype: "Small Text" },
    ],
    primary_action_label: __("Pay"),
    primary_action(v) {
      frappe.call({
        method: "iba_erp.payroll.pay_salary", freeze: true,
        args: { employee: emp, salary_month: f.month, salary_year: f.year, amount: v.amount,
                payment_date: v.payment_date, payment_account: v.payment_account, note: v.note },
        callback() { d.hide(); frappe.show_alert({ message: __("Payment recorded"), indicator: "green" }); rep.refresh(); },
      });
    },
  });
  d.show();
};
frappe.query_reports["IBA Payroll Status"] = {
  filters: [
    { fieldname: "company", label: __("Company"), fieldtype: "Link", options: "Company" },
    { fieldname: "month", label: __("Month (BS)"), fieldtype: "Select", options: IBA_MONTHS.join("\n"), default: iba_bs_now().month, reqd: 1 },
    { fieldname: "year", label: __("Year (BS)"), fieldtype: "Int", default: iba_bs_now().year, reqd: 1 },
  ],
  formatter: function (value, row, column, data, default_formatter) {
    value = default_formatter(value, row, column, data);
    if (!data) return value;
    if (column.fieldname === "status") {
      const c = { Paid: "green", Partial: "orange", Unpaid: "red" }[data.status];
      return `<span class="indicator-pill ${c}">${data.status}</span>`;
    }
    if (column.fieldname === "progress") {
      return `<div style="background:#e5e7eb;border-radius:4px;height:8px;width:80px;display:inline-block"><div style="background:#2e7d32;height:8px;border-radius:4px;width:${data.progress}%"></div></div> ${data.progress}%`;
    }
    if (column.fieldname === "action") {
      return data.status === "Paid" ? "" : `<button class="btn btn-xs btn-primary" onclick="iba_pay('${data.employee}')">Pay</button>`;
    }
    return value;
  },
};
'''


HISTORY_SCRIPT = r'''
f = [["docstatus", "=", 1]]
if filters.get("company"):
    f.append(["company", "=", filters.get("company")])
if filters.get("employee"):
    f.append(["employee", "=", filters.get("employee")])
if filters.get("from_date"):
    f.append(["payment_date", ">=", filters.get("from_date")])
if filters.get("to_date"):
    f.append(["payment_date", "<=", filters.get("to_date")])
rows = frappe.get_list("IBA Salary Payment", filters=f, order_by="payment_date desc, creation desc", limit_page_length=2000,
    fields=["name", "payment_date", "employee_name", "company", "salary_month", "salary_year", "amount", "payment_account", "journal_entry", "note"])
columns = [
    {"label": "Date", "fieldname": "payment_date", "fieldtype": "Date", "width": 100},
    {"label": "Employee", "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
    {"label": "For Month", "fieldname": "salary_month", "fieldtype": "Data", "width": 100},
    {"label": "Year", "fieldname": "salary_year", "fieldtype": "Int", "width": 70},
    {"label": "Amount", "fieldname": "amount", "fieldtype": "Currency", "width": 120},
    {"label": "Paid From", "fieldname": "payment_account", "fieldtype": "Link", "options": "Account", "width": 200},
    {"label": "Payment", "fieldname": "name", "fieldtype": "Link", "options": "IBA Salary Payment", "width": 130},
    {"label": "Journal Entry", "fieldname": "journal_entry", "fieldtype": "Link", "options": "Journal Entry", "width": 130},
    {"label": "Note", "fieldname": "note", "fieldtype": "Data", "width": 200},
]
data = [columns, rows]
'''

HISTORY_JS = r'''
frappe.query_reports["IBA Salary Payment History"] = {
  filters: [
    { fieldname: "company", label: __("Company"), fieldtype: "Link", options: "Company" },
    { fieldname: "employee", label: __("Employee"), fieldtype: "Link", options: "IBA Employee" },
    { fieldname: "from_date", label: __("From"), fieldtype: "Date" },
    { fieldname: "to_date", label: __("To"), fieldtype: "Date" },
  ],
};
'''


YEARLY_SCRIPT = r'''
year = frappe.utils.cint(filters.get("year"))
names = ["Baisakh", "Jestha", "Ashadh", "Shrawan", "Bhadra", "Ashwin", "Kartik", "Mangsir", "Poush", "Magh", "Falgun", "Chaitra"]
ef = {}
if filters.get("company"):
    ef["company"] = filters.get("company")
emps = frappe.get_list("IBA Employee", filters=ef, order_by="employee_name asc", fields=["name", "employee_name", "monthly_salary"])
rows = frappe.db.sql("""SELECT employee, salary_month, SUM(amount) AS paid FROM `tabIBA Salary Payment`
    WHERE docstatus = 1 AND salary_year = %s GROUP BY employee, salary_month""", (year,), as_dict=1)
m = {}
for r in rows:
    m[r.employee + "|" + r.salary_month] = frappe.utils.flt(r.paid)
columns = [{"label": "Employee", "fieldname": "employee_name", "fieldtype": "Data", "width": 180},
    {"label": "Monthly Salary", "fieldname": "salary", "fieldtype": "Currency", "width": 110}]
i = 0
for nm in names:
    i = i + 1
    columns.append({"label": nm, "fieldname": "m" + str(i), "fieldtype": "Currency", "width": 95})
columns.append({"label": "Total Paid", "fieldname": "total", "fieldtype": "Currency", "width": 120})
result = []
for e in emps:
    row = {"employee_name": e.employee_name, "salary": e.monthly_salary}
    tot = 0
    i = 0
    for nm in names:
        i = i + 1
        v = m.get(e.name + "|" + nm, 0)
        row["m" + str(i)] = v
        tot = tot + v
    row["total"] = tot
    result.append(row)
data = [columns, result]
'''

YEARLY_JS = r'''
frappe.query_reports["IBA Salary Yearly Summary"] = {
  filters: [
    { fieldname: "company", label: __("Company"), fieldtype: "Link", options: "Company" },
    { fieldname: "year", label: __("Year (BS)"), fieldtype: "Int", default: new Date().getFullYear() + 57, reqd: 1 },
  ],
};
'''


def _report(name, script, js):
    if frappe.db.exists("Report", name):
        frappe.delete_doc("Report", name, force=1, ignore_permissions=True)
    r = frappe.new_doc("Report")
    r.report_name = name
    r.ref_doctype = "IBA Employee"
    r.report_type = "Script Report"
    r.is_standard = "No"
    r.module = "IBA ERP"
    r.report_script = script
    r.javascript = js
    for role in ("System Manager", "Accounts Manager", "Accounts User"):
        r.append("roles", {"role": role})
    r.insert(ignore_permissions=True)


def make_reports():
    _report("IBA Payroll Status", STATUS_SCRIPT, STATUS_JS)
    _report("IBA Salary Payment History", HISTORY_SCRIPT, HISTORY_JS)
    _report("IBA Salary Yearly Summary", YEARLY_SCRIPT, YEARLY_JS)
    frappe.db.commit()
    print("reports ready")


def make_sidebar():
    sections = [
        ("Employees", [("Employees", "DocType", "IBA Employee"), ("Departments", "DocType", "Department"), ("Designations", "DocType", "Designation")]),
        ("Payroll", [("Payroll Dashboard", "Report", "IBA Payroll Status"), ("Salary Payments", "DocType", "IBA Salary Payment")]),
        ("Reports", [("Payment History", "Report", "IBA Salary Payment History"), ("Yearly Summary", "Report", "IBA Salary Yearly Summary")]),
    ]
    sb = frappe.get_doc("Workspace Sidebar", "Employee And Payroll")
    sb.items = []
    for sec, links in sections:
        sb.append("items", {"label": sec, "type": "Section Break"})
        for label, lt, to in links:
            if frappe.db.exists(lt, to):
                sb.append("items", {"label": label, "type": "Link", "link_type": lt, "link_to": to, "child": 1})
            else:
                print("missing:", lt, to)
    sb.save(ignore_permissions=True)
    frappe.db.commit()
    print("sidebar ready")


def run():
    make_doctypes()
    make_reports()
    make_sidebar()
