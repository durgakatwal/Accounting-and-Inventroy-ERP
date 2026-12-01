app_name = "iba_erp"
app_title = "IBA ERP"
app_publisher = "Durga Katwal"
app_description = "pos and accounting software"
app_email = "dkatwal254@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "iba_erp",
# 		"logo": "/assets/iba_erp/logo.png",
# 		"title": "IBA ERP",
# 		"route": "/iba_erp",
# 		"has_permission": "iba_erp.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/iba_erp/css/iba_erp.css"
# app_include_js = "/assets/iba_erp/js/iba_erp.js"

# include js, css files in header of web template
# web_include_css = "/assets/iba_erp/css/iba_erp.css"
# web_include_js = "/assets/iba_erp/js/iba_erp.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "iba_erp/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "iba_erp/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "iba_erp.utils.jinja_methods",
# 	"filters": "iba_erp.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "iba_erp.install.before_install"
# after_install = "iba_erp.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "iba_erp.uninstall.before_uninstall"
# after_uninstall = "iba_erp.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "iba_erp.utils.before_app_install"
# after_app_install = "iba_erp.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "iba_erp.utils.before_app_uninstall"
# after_app_uninstall = "iba_erp.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "iba_erp.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "iba_erp.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"iba_erp.tasks.all"
# 	],
# 	"daily": [
# 		"iba_erp.tasks.daily"
# 	],
# 	"hourly": [
# 		"iba_erp.tasks.hourly"
# 	],
# 	"weekly": [
# 		"iba_erp.tasks.weekly"
# 	],
# 	"monthly": [
# 		"iba_erp.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "iba_erp.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "iba_erp.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "iba_erp.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "iba_erp.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["iba_erp.utils.before_request"]
# after_request = ["iba_erp.utils.after_request"]

# Job Events
# ----------
# before_job = ["iba_erp.utils.before_job"]
# after_job = ["iba_erp.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"iba_erp.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_string


fixtures = [
    {"dt": "DocType", "filters": [["name", "in", ["Student", "Visitor Entry"]]]},
    {"dt": "Workspace", "filters": [["name", "in", ["IBA Dashboard", "IBA CRM", "IBA Reports", "IBA Accounting", "Inventory", "POS Sales", "Bank And Cash"]]]},
    {"dt": "Workspace Sidebar", "filters": [["name", "in", ["IBA Dashboard", "IBA CRM", "IBA Reports", "IBA Accounting", "Inventory", "POS Sales", "Bank And Cash"]]]},
    {"dt": "Report", "filters": [["name", "in", ["IBA Supplier Due Summary", "IBA Customer Due Summary", "IBA Executive Dashboard", "IBA Item Stock Report", "IBA Low Stock Report", "IBA Student Enrollment by Date", "IBA Course-wise Enrollment", "IBA Student Fee Due", "IBA Follow-up Due", "IBA Transaction Details", "IBA Expense Details", "IBA Income Details", "IBA Supplier Ledger", "IBA Customer Ledger", "IBA Bank and Cash Balances", "IBA Expense Balances", "IBA Income Balances", "VAT Report", "Internal Audit Report"]]]},
    {"dt": "Custom Field", "filters": [["dt", "in", ["Sales Invoice", "Payment Entry", "Item", "Customer", "Supplier", "Student", "Visitor Entry"]]]},
    {"dt": "Property Setter", "filters": [["doc_type", "in", ["Item", "Payment Entry"]]]},
    {"dt": "Server Script", "filters": [["name", "in", ["Student Auto Create Customer", "Visitor Entry Convert to Student"]]]},
    {"dt": "Client Script", "filters": [["name", "in", ["Item List Bulk Reorder Level", "Student Generate Invoice Button"]]]},
    {"dt": "Number Card", "filters": [["name", "in", ["Total Students (KPI)", "Total Items (KPI)", "Outstanding Payables (KPI)", "Outstanding Receivables (KPI)", "Payments Made (KPI)", "Payments Received (KPI)", "Total Purchase (KPI)", "Total Sales (KPI)"]]]},
    {"dt": "Dashboard Chart", "filters": [["name", "in", ["IBA Payments Made Trend", "IBA Stock Value Movement", "IBA Conversion Status", "IBA Visitor Trend", "IBA Student Enrollment Trend", "IBA Payments Received Trend", "IBA Purchase Trend", "IBA Sales Trend"]]]},
    {"dt": "Dashboard", "filters": [["name", "in", ["IBA Executive Dashboard", "IBA CRM Dashboard"]]]},
]


app_include_js = ["/assets/iba_erp/js/sidebar_persist7.js", "/assets/iba_erp/js/iba_company_switch.js", "/assets/iba_erp/js/iba_low_stock.js"]


boot_session = "iba_erp.boot.boot_session"

doc_events = {
    "Stock Ledger Entry": {"after_insert": "iba_erp.low_stock.on_sle"},
    "IBA Salary Payment": {"before_submit": "iba_erp.payroll.before_submit", "on_submit": "iba_erp.payroll.on_submit", "on_cancel": "iba_erp.payroll.on_cancel"}
}

page_js = {"point-of-sale": "public/js/iba_pos_batch.js"}
