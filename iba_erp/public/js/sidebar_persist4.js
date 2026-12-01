(function () {
        const KEY = "iba_last_sidebar";
        const IBA = ["IBA Reports", "IBA CRM", "IBA Accounting", "IBA Dashboard", "Bank And Cash", "POS Sales", "Inventory"];

        function patch() {
                const sb = frappe.app && frappe.app.sidebar;
                if (!sb) return false;
                if (sb.__persist_patched) return true;
                sb.__persist_patched = true;
                sb.__initial = true;
                let timer_started = false;
                const exists = (n) => n && frappe.boot.workspace_sidebar_item[n.toLowerCase()];

                function report_cands(me) {
                        const route = frappe.get_route();
                        if (route[0] !== "query-report") return null;
                        return me.get_workspace_sidebars(route[route.length - 1]) || [];
                }

                const orig_setup = sb.setup;
                sb.setup = function (title) {
                        const rest = Array.prototype.slice.call(arguments, 1);
                        try {
                                const recent = this.__initial || (this.__route_ts && Date.now() - this.__route_ts < 2500);
                                if (!this.__restoring && recent && title) {
                                        const cands = report_cands(this);
                                        if (cands && cands.length) {
                                                const prev = this.__last_good || sessionStorage.getItem(KEY);
                                                let target = null;
                                                if (prev && cands.includes(prev) && exists(prev)) target = prev;
                                                else if (cands.includes(title)) target = title;
                                                else target = cands.find((c) => IBA.includes(c) && exists(c)) || null;
                                                if (target) title = target;
                                        }
                                }
                        } catch (e) { console.log(e); }
                        if (title) {
                                this.__last_good = title;
                                if (!this.__initial && !this.__restoring) {
                                        try { sessionStorage.setItem(KEY, title); } catch (e) {}
                                }
                        }
                        return orig_setup.apply(this, [title].concat(rest));
                };

                function use(me, name) {
                        if (me.sidebar_title !== name) {
                                me.__restoring = true;
                                me.setup(name);
                                me.__restoring = false;
                        }
                        me.set_active_workspace_item();
                }

                const orig_set = sb.set_workspace_sidebar;
                sb.set_workspace_sidebar = function (router) {
                        this.__route_ts = Date.now();
                        if (!timer_started) {
                                timer_started = true;
                                setTimeout(() => { sb.__initial = false; }, 1500);
                        }
                        try {
                                const route = frappe.get_route();
                                const entity = route.length >= 2 ? route[route.length - 1] : route[0];
                                const cands = this.get_workspace_sidebars(entity) || [];
                                const saved = sessionStorage.getItem(KEY);
                                if (route[0] === "query-report") {
                                        let pick = saved && cands.includes(saved) && exists(saved) ? saved : null;
                                        if (!pick) pick = cands.find((c) => IBA.includes(c) && exists(c)) || null;
                                        if (pick) {
                                                try { sessionStorage.setItem(KEY, pick); } catch (e) {}
                                                use(this, pick);
                                                return;
                                        }
                                } else if (this.__initial && saved && exists(saved) && cands.includes(saved)) {
                                        use(this, saved);
                                        return;
                                }
                        } catch (e) {
                                this.__restoring = false;
                                console.log(e);
                        }
                        return orig_set.apply(this, arguments);
                };
                return true;
        }

        const t = setInterval(() => { if (patch()) clearInterval(t); }, 50);
})();
