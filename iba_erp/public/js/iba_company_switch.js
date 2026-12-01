(function () {
  function cur() {
    return frappe.defaults.get_user_default("Company") || (frappe.boot.sysdefaults || {}).company || "(none)";
  }
  function init() {
    if (!(window.frappe && frappe.boot && frappe.session && frappe.session.user !== "Guest" && document.body)) return false;
    if (document.getElementById("iba-co")) return true;
    var el = document.createElement("div");
    el.id = "iba-co";
    el.style.cssText = "position:fixed;right:16px;bottom:16px;z-index:1050;background:#1f2937;color:#fff;padding:8px 14px;border-radius:20px;font-size:13px;font-weight:600;cursor:pointer;box-shadow:0 2px 8px rgba(0,0,0,.3)";
    el.textContent = "Company: " + cur() + " \u25BE";
    el.title = "Click to switch company";
    el.onclick = function () {
      frappe.call({ method: "iba_erp.company_switch.get_companies" }).then(function (r) {
        var d = new frappe.ui.Dialog({
          title: "Switch Company",
          fields: [{ fieldname: "company", fieldtype: "Select", label: "Company", reqd: 1, options: (r.message || []).join("\n"), default: cur() }],
          primary_action_label: "Switch",
          primary_action: function (v) {
            frappe.call({ method: "iba_erp.company_switch.set_company", args: { company: v.company } }).then(function () {
              d.hide();
              window.location.reload();
            });
          },
        });
        d.show();
      });
    };
    document.body.appendChild(el);
    return true;
  }
  var t = setInterval(function () { try { if (init()) clearInterval(t); } catch (e) {} }, 500);
  setTimeout(function () { clearInterval(t); }, 60000);
})();
