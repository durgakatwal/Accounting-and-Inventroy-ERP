import frappe

TEMPLATE = """frappe.ui.form.on("__DT__", {
  setup(frm) {
    frm.set_query("__F__", function (doc) {
      return { filters: { company: doc.company, is_group: 0 } };
    });
  },
  company(frm) {
    var v = frm.doc.__F__;
    if (!v) return;
    frappe.db.get_value("Warehouse", v, "company").then(function (r) {
      if (r.message && r.message.company !== frm.doc.company) frm.set_value("__F__", null);
    });
  },
});
"""


def create():
    fields = frappe.get_all("Custom Field", filters={"options": "Warehouse", "fieldtype": "Link"},
                            fields=["dt", "fieldname", "label"])
    for f in fields:
        meta = frappe.get_meta(f.dt)
        if meta.istable:
            print("SKIP (child table):", f.dt, f.fieldname)
            continue
        if not meta.has_field("company"):
            print("SKIP (no company field):", f.dt, f.fieldname)
            continue
        name = "IBA Branch Filter - %s - %s" % (f.dt, f.fieldname)
        js = TEMPLATE.replace("__DT__", f.dt).replace("__F__", f.fieldname)
        if frappe.db.exists("Client Script", name):
            frappe.db.set_value("Client Script", name, {"script": js, "enabled": 1})
        else:
            frappe.get_doc({"doctype": "Client Script", "name": name, "dt": f.dt, "view": "Form",
                            "enabled": 1, "script": js}).insert(ignore_permissions=True)
        print("OK:", f.dt, f.fieldname, "(" + (f.label or "") + ")")
    frappe.db.commit()
