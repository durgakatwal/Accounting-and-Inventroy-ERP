def boot_session(bootinfo):
	"""Remove the auto-generated 'IBA ERP' module sidebar so the real IBA sidebars win."""
	items = bootinfo.get("workspace_sidebar_item") or {}
	items.pop("iba erp", None)
