(function () {
  try {
    const timer = setInterval(function () {
      try {
        if (!(window.erpnext && erpnext.PointOfSale && erpnext.PointOfSale.Controller)) return;
        clearInterval(timer);
        const C = erpnext.PointOfSale.Controller.prototype;
        if (C._iba_patched) return;
        C._iba_patched = true;
        const orig = C.check_serial_batch_selection_needed;
        C.check_serial_batch_selection_needed = function (item_row) {
          if (item_row.has_serial_no) return orig.call(this, item_row);
          if (!item_row.batch_no) {
            const me = this;
            frappe.call({
              method: "iba_erp.pos_batch.get_earliest_batch",
              args: { item_code: item_row.item_code, warehouse: item_row.warehouse || me.settings.warehouse },
              callback: async function (r) {
                const m = r.message || {};
                if (!m.has_batch_no) return;
                item_row.has_batch_no = 1;
                if (m.batch_no) {
                  await frappe.model.set_value(item_row.doctype, item_row.name, "batch_no", m.batch_no);
                  me.update_cart_html(item_row);
                } else {
                  frappe.show_alert({ message: __("No unexpired stock for {0}", [item_row.item_code]), indicator: "red" });
                }
              },
            });
          }
          return false;
        };
      } catch (e) { console.error("iba_pos_batch", e); }
    }, 1000);
  } catch (e) { console.error("iba_pos_batch", e); }
})();
