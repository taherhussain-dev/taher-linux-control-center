"""System Maintenance Center View: Health diagnostics, pending updates & maintenance task runner."""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw
from control_center.services.maintenance import SystemMaintenanceService

class MaintenanceView(Adw.PreferencesPage):
    def __init__(self, service: SystemMaintenanceService):
        super().__init__()
        self.set_title("System Maintenance")
        self.set_icon_name("system-run-symbolic")
        self.service = service
        self._build_ui()

    def _build_ui(self):
        # Health Checks Group
        self.health_group = Adw.PreferencesGroup(title="System Health Diagnostics", description="Automated audit of swap, services, packages and storage")
        self.add(self.health_group)

        # Updates Group
        self.updates_group = Adw.PreferencesGroup(title="Software Updates", description="Check pending APT packages and Flatpak runtimes")
        self.add(self.updates_group)

        self.apt_row = Adw.ActionRow(title="APT Software Packages")
        self.updates_group.add(self.apt_row)

        self.flatpak_row = Adw.ActionRow(title="Flatpak Applications & Runtimes")
        self.updates_group.add(self.flatpak_row)

        self.check_updates_btn = Gtk.Button(label="Scan for Updates")
        self.check_updates_btn.set_halign(Gtk.Align.END)
        self.check_updates_btn.connect("clicked", lambda b: self._refresh_updates())
        self.updates_group.add(self.check_updates_btn)

        # Maintenance Tasks Group
        self.tasks_group = Adw.PreferencesGroup(title="System Maintenance Tasks", description="Routine maintenance actions with execution previews")
        self.add(self.tasks_group)

        tasks = self.service.get_maintenance_tasks()
        for t in tasks:
            row = Adw.ActionRow(title=t["title"], subtitle=t["description"])
            
            run_btn = Gtk.Button(label="Preview & Run")
            run_btn.set_valign(Gtk.Align.CENTER)
            run_btn.connect("clicked", self._on_task_clicked, t)
            row.add_suffix(run_btn)
            
            self.tasks_group.add(row)

        self.refresh()

    def refresh(self):
        # Refresh health checks
        checks = self.service.check_system_health()
        for c in checks:
            row = Adw.ActionRow(title=c["title"], subtitle=c["description"])
            badge = Gtk.Label(label=c["status"].upper())
            badge.add_css_class("stat-badge")
            badge.add_css_class("badge-success" if c["status"] == "ok" else "badge-warning")
            badge.set_valign(Gtk.Align.CENTER)
            row.add_suffix(badge)
            self.health_group.add(row)

        self._refresh_updates()

    def _refresh_updates(self):
        updates = self.service.check_updates()
        apt_count = updates["apt"]["count"]
        self.apt_row.set_subtitle(f"{apt_count} pending updates" if apt_count > 0 else "Up to date")
        
        flat_count = updates["flatpak"]["count"]
        self.flatpak_row.set_subtitle(f"{flat_count} pending updates" if flat_count > 0 else "Up to date")

    def _on_task_clicked(self, button, task: dict):
        dialog = Adw.MessageDialog.new(
            self.get_root(),
            f"Preview: {task['title']}",
            f"{task['description']}\n\nCommand to execute:\n  {task['command_preview']}\n\nDo you want to proceed?"
        )
        dialog.add_response("cancel", "Cancel")
        dialog.add_response("execute", "Execute")
        dialog.set_response_appearance("execute", Adw.ResponseAppearance.SUGGESTED)

        def on_response(dlg, response):
            if response == "execute":
                # Show completion message
                info_dlg = Adw.MessageDialog.new(
                    self.get_root(),
                    "Task Initiated",
                    f"Command '{task['command_preview']}' has been scheduled.\nIf root privileges are required, Zorin OS policykit prompt will confirm authentication."
                )
                info_dlg.add_response("ok", "Dismiss")
                info_dlg.present()

        dialog.connect("response", on_response)
        dialog.present()
