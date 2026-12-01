$(document).on("startup", function () {
  frappe.realtime.on("iba_low_stock", function (d) {
    frappe.show_alert({
      message: __("Low stock: {0} in {1} - {2} left (threshold {3})",
        [d.item_name, d.warehouse, d.qty, d.threshold]),
      indicator: "red",
    }, 15);
  });
});
