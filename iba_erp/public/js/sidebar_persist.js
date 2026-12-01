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

                const orig_setup = sb.setup;
                sb.setup = function (title) {
                        if (title && !this.__initial && !this.__restoring) {
                                try { sessionStorage.setItem(KEY, title); } catch (e) {}
                        }
                        return orig_setup.apply(this, arguments);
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
                        if (!timer_started) {
                                timer_started = true;
                                setTimeout(() => { sb.__initial = false; }, 1500);
                        }
                        try {
                                const route = frappe.get_route();
                                const entity = route.length >= 2 ? route[route.length - 1] : route[0];
                                const cands = this.get_workspace_sidebars(entity) || [];
                                const saved = sessionStorage.getItem(KEY);
                                const exists = (n) => n && frappe.boot.workspace_sidebar_item[n.toLowerCase()];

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
