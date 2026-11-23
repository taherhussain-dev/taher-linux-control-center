"""Storage Analyzer View: Disk breakdown, category sizing, large files inspector & safe cleanup."""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw
from control_center.services.storage_analyzer import StorageAnalyzerService

class StorageView(Adw.PreferencesPage):
    def __init__(self, service: StorageAnalyzerService):
        super().__init__()
        self.set_title("Storage Analyzer")
        self.set_icon_name("drive-harddisk-symbolic")
        self.service = service
        self.selected_candidates = set()
        self._build_ui()

    def _build_ui(self):
        # Overview Group
        self.overview_group = Adw.PreferencesGroup(title="Storage Overview", description="Internal NVMe SSD capacity and allocation")
        self.add(self.overview_group)

        self.disk_row = Adw.ActionRow(title="Primary Partition (Root /)")
        self.disk_bar = Gtk.ProgressBar()
        self.disk_bar.set_valign(Gtk.Align.CENTER)
        self.disk_bar.set_size_request(160, -1)
        self.disk_bar.set_show_text(True)
        self.disk_row.add_suffix(self.disk_bar)
        self.overview_group.add(self.disk_row)

        # Categories Group
        self.cat_group = Adw.PreferencesGroup(title="Space Consumption by Category", description="Estimated file space inside user directory")
        self.add(self.cat_group)

        # Safe Cleanup Center Group
        self.cleanup_group = Adw.PreferencesGroup(title="Safe Cleanup Center", description="Review temporary caches and safe cleanup options")
        self.add(self.cleanup_group)

        self.cleanup_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.cleanup_group.add(self.cleanup_box)

        # Clean button
        self.clean_button = Gtk.Button(label="Clean Selected Caches")
        self.clean_button.add_css_class("suggested-action")
        self.clean_button.set_halign(Gtk.Align.END)
        self.clean_button.connect("clicked", self._on_clean_clicked)
        self.cleanup_group.add(self.clean_button)

        self.status_label = Gtk.Label(label="")
        self.status_label.set_halign(Gtk.Align.START)
        self.status_label.set_wrap(True)
        self.cleanup_group.add(self.status_label)

        # Largest Files Group
        self.large_group = Adw.PreferencesGroup(title="Largest Files in User Directory (> 5 MB)")
        self.add(self.large_group)

        self.refresh()

    def refresh(self):
        # 1. Update Overview
        overview = self.service.get_filesystem_overview()
        used_gb = round(overview["used_bytes"] / (1024**3), 1)
        tot_gb = round(overview["total_bytes"] / (1024**3), 1)
        free_gb = round(overview["free_bytes"] / (1024**3), 1)
        self.disk_bar.set_fraction(overview["percent"] / 100.0)
        self.disk_bar.set_text(f"{overview['percent']}%")
        self.disk_row.set_subtitle(f"{used_gb} GB used • {free_gb} GB free of {tot_gb} GB total")

        # 2. Update Categories
        cats = self.service.analyze_home_categories()
        for cat_name, cat_data in cats.items():
            row = Adw.ActionRow(title=cat_name)
            mb = round(cat_data["size_bytes"] / (1024**2), 1)
            row.set_subtitle(f"{cat_data['file_count']} files • {mb} MB")
            badge = Gtk.Label(label=f"{mb} MB")
            badge.add_css_class("stat-badge")
            badge.add_css_class("badge-accent")
            badge.set_valign(Gtk.Align.CENTER)
            row.add_suffix(badge)
            self.cat_group.add(row)

        # 3. Update Cleanup Candidates
        while child := self.cleanup_box.get_first_child():
            self.cleanup_box.remove(child)

        candidates = self.service.scan_cleanup_candidates()
        for c in candidates:
            row = Adw.ActionRow(title=c["title"], subtitle=c["description"])
            sz_mb = round(c["size_bytes"] / (1024**2), 2)
            
            badge = Gtk.Label(label=f"{sz_mb} MB")
            badge.add_css_class("stat-badge")
            badge.add_css_class("badge-warning" if sz_mb > 50 else "badge-accent")
            badge.set_valign(Gtk.Align.CENTER)
            row.add_suffix(badge)

            # Check switch
            switch = Gtk.Switch()
            switch.set_valign(Gtk.Align.CENTER)
            switch.set_active(c["safe"] and sz_mb > 0)
            if switch.get_active():
                self.selected_candidates.add(c["id"])

            def on_switch_toggled(sw, _, cand_id=c["id"]):
                if sw.get_active():
                    self.selected_candidates.add(cand_id)
                else:
                    self.selected_candidates.discard(cand_id)

            switch.connect("notify::active", on_switch_toggled)
            row.add_suffix(switch)
            self.cleanup_box.append(row)

        # 4. Largest Files
        largest = self.service.find_largest_items(limit=6)
        for item in largest:
            row = Adw.ActionRow(title=item["name"])
            mb = round(item["size_bytes"] / (1024**2), 1)
            row.set_subtitle(f"Size: {mb} MB • {item['path']}")
            self.large_group.add(row)

    def _on_clean_clicked(self, button):
        if not self.selected_candidates:
            self.status_label.set_text("No cleanup categories selected.")
            return

        # Show confirmation dialog
        dialog = Adw.MessageDialog.new(
            self.get_root(),
            "Confirm Safe Cleanup",
            "Are you sure you want to clean the selected caches? No personal documents or files will be touched."
        )
        dialog.add_response("cancel", "Cancel")
        dialog.add_response("clean", "Proceed Clean")
        dialog.set_response_appearance("clean", Adw.ResponseAppearance.DESTRUCTIVE)

        def on_dialog_response(dlg, response):
            if response == "clean":
                freed, logs = self.service.execute_safe_cleanup(list(self.selected_candidates))
                freed_mb = round(freed / (1024**2), 1)
                self.status_label.set_text(f"Cleanup finished! Recovered {freed_mb} MB.\n" + "\n".join(logs))
                self.refresh()

        dialog.connect("response", on_dialog_response)
        dialog.present()
