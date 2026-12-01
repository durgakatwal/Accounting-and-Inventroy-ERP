(function () {
  var KEY = "iba_last_sidebar", MAPKEY = "iba_route_map";
  var IBA = ["IBA Reports", "IBA CRM", "IBA Accounting", "IBA Dashboard", "Bank And Cash", "POS Sales", "Inventory"];
  var SKIP = ["List", "Form", "Report", "Tree", "Dashboard", "view", "Workspaces", "query-report", "Calendar", "Kanban", "Image", "Gantt", "Inbox", "Map"];
  var ICONRE = /desktop-icon|desktop-container|icon-title|app-icon/i;
  var click_ts = 0, click_name = null, click_sticky = null;
  function dbg() { try { if (sessionStorage.getItem("iba_debug")) console.log.apply(console, ["[iba-sb]"].concat([].slice.call(arguments))); } catch (e) {} }
  function fresh() { return Date.now() - click_ts < 3000; }
  function saved() { try { return sessionStorage.getItem(KEY); } catch (e) { return null; } }
  function save(n) { try { if (n) sessionStorage.setItem(KEY, n); } catch (e) {} }
  function exists(n) { return n && frappe.boot.workspace_sidebar_item[n.toLowerCase()]; }
  function rbase() { return frappe.get_route().slice(0, 2).join("/"); }
  function getmap() { try { return JSON.parse(sessionStorage.getItem(MAPKEY) || "{}"); } catch (e) { return {}; } }
  function setmap(name) { try { var m = getmap(); m[rbase()] = name; sessionStorage.setItem(MAPKEY, JSON.stringify(m)); } catch (e) {} }

  document.addEventListener("click", function (e) {
    click_ts = Date.now();
    click_name = null;
    click_sticky = null;
    try {
      var el = e.target, hops = 0, isicon = false, insb = false, inhead = false, texts = [];
      while (el && el !== document.body && hops < 8) {
        var c = (el.className && el.className.toString()) || "";
        if (ICONRE.test(c)) isicon = true;
        if (/sidebar/i.test(c)) insb = true;
        if (/sidebar-header|app-switcher|dropdown|desktop/i.test(c)) inhead = true;
        if (hops < 6) {
          var t = ((el.innerText || "").trim().split("\n")[0] || "").trim();
          if (t && t.length < 40) texts.push(t);
        }
        el = el.parentElement; hops++;
      }
      if (isicon) {
        for (var i = 0; i < texts.length; i++) {
          if (exists(texts[i])) { click_name = texts[i]; break; }
        }
      }
      var sb = frappe.app && frappe.app.sidebar;
      if (!click_name && insb && !inhead && e.target.closest && e.target.closest("a") && sb && sb.sidebar_title && exists(sb.sidebar_title)) {
        click_sticky = sb.sidebar_title;
      }
      dbg("click", isicon, click_name, "sticky", click_sticky);
    } catch (err) {}
  }, true);

  function patch() {
    var sb = frappe.app && frappe.app.sidebar;
    if (!sb) return false;
    if (sb.__persist7) return true;
    sb.__persist7 = true;

    function route_cands(me) {
      var out = [];
      frappe.get_route().forEach(function (r) {
        if (!r || SKIP.indexOf(r) > -1) return;
        (me.get_workspace_sidebars(r) || []).forEach(function (c) { if (out.indexOf(c) < 0) out.push(c); });
      });
      return out;
    }
    function is_report() { return frappe.get_route()[0] === "query-report"; }

    var orig_setup = sb.setup;
    sb.setup = function (title) {
      var rest = Array.prototype.slice.call(arguments, 1);
      try {
        if (!this.__restoring && title) {
          if (this.__auto) {
            // frappe's own guess inside set_workspace_sidebar: keep it
          } else if (fresh()) {
            if (click_name) title = click_name;
            else if (click_sticky) title = click_sticky;
          } else {
            var s = saved();
            if (s && exists(s) && route_cands(this).indexOf(s) > -1) title = s;
          }
          save(title);
          dbg("setup", title);
        }
      } catch (e) { console.log(e); }
      return orig_setup.apply(this, [title].concat(rest));
    };

    function use(me, name) {
      if (me.sidebar_title !== name) {
        me.__restoring = true;
        try { me.setup(name); } finally { me.__restoring = false; }
      }
      if (me.set_active_workspace_item) me.set_active_workspace_item();
    }

    var orig_set = sb.set_workspace_sidebar;
    sb.set_workspace_sidebar = function (router) {
      try {
        var cands = route_cands(this), pick = null, forced = null, s = saved(), mapped = getmap()[rbase()];
        if (fresh() && click_name && exists(click_name)) forced = click_name;
        else if (fresh() && click_sticky && exists(click_sticky)) forced = click_sticky;
        if (forced) { pick = forced; setmap(forced); }
        else if (mapped && exists(mapped)) pick = mapped;
        else if (s && exists(s) && cands.indexOf(s) > -1) pick = s;
        else if (is_report()) pick = cands.filter(function (c) { return IBA.indexOf(c) > -1 && exists(c); })[0] || null;
        dbg("route", frappe.get_route().join("/"), "cands", cands, "saved", s, "mapped", mapped, "pick", pick);
        if (pick) { save(pick); use(this, pick); return; }
      } catch (e) { this.__restoring = false; console.log(e); }
      this.__auto = true;
      try { return orig_set.apply(this, arguments); } finally { this.__auto = false; }
    };
    return true;
  }
  var t = setInterval(function () { if (patch()) clearInterval(t); }, 50);
})();
