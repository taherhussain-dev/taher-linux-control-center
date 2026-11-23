"""Backup Assistant View: Create compressed archives, verify SHA-256 integrity & restore."""

import os
from pathlib import Path
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw
from control_center.services.backup_manager import BackupManagerService
from control_center.config import BACKUP_DIR_DEFAULT

class BackupView(Adw.PreferencesPage):
    def __init__(self, service: BackupManagerService):
        super().__init__()
        self.set_title("Backup Assistant")
        self.set_icon_name("document-save-symbolic")
        self.service = service
        self._build_ui()

    def _build_ui(self):
        # Create Backup Group
        self.create_group = Adw.PreferencesGroup(title="Create New Backup", description="Archive personal documents with SHA-256 cryptographic verification")
        self.add(self.create_group)

        # Name Entry
        self.name_entry_row = Adw.EntryRow(title="Backup Archive Name")
        self.name_entry_row.set_text("Personal_Documents")
        self.create_group.add(self.name_entry_row)

        # Source folder
        self.source_row = Adw.ActionRow(title="Source Directory", subtitle=str(Path.home() / "Documents"))
        self.create_group.add(self.source_row)

        # Destination folder
        self.dest_row = Adw.ActionRow(title="Backup Destination", subtitle=str(BACKUP_DIR_DEFAULT))
        self.create_group.add(self.dest_row)

        # Format
        self.format_row = Adw.ActionRow(title="Compression Format", subtitle="tar.gz (Gzip Compressed Tarball)")
        self.create_group.add(self.format_row)

        # Create button
        self.create_btn = Gtk.Button(label="Start Backup Archive")
        self.create_btn.add_css_class("suggested-action")
        self.create_btn.set_halign(Gtk.Align.END)
        self.create_btn.connect("clicked", self._on_start_backup)
        self.create_group.add(self.create_btn)

        self.status_label = Gtk.Label(label="")
        self.status_label.set_halign(Gtk.Align.START)
        self.status_label.set_wrap(True)
        self.create_group.add(self.status_label)

        # History Group
        self.history_group = Adw.PreferencesGroup(title="Previous Backups & Catalog", description="Archived packages with integrity status")
        self.add(self.history_group)

        self.history_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.history_group.add(self.history_box)

        self.refresh_history()

    def refresh_history(self):
        while child := self.history_box.get_first_child():
            self.history_box.remove(child)

        backups = self.service.list_backups()
        if not backups:
            no_row = Adw.ActionRow(title="No Previous Backups Found", subtitle="Click 'Start Backup Archive' above to create your first backup.")
            self.history_box.append(no_row)
            return

        for b in backups:
            row = Adw.ActionRow()
            mb = round(b["size_bytes"] / (1024**2), 2)
            row.set_title(f"{b['name']} ({mb} MB)")
            row.set_subtitle(f"Saved: {b['created_at'][:16].replace('T', ' ')} • {Path(b['backup_file']).name}")

            # Verify Button
            verify_btn = Gtk.Button(label="Verify Integrity")
            verify_btn.set_valign(Gtk.Align.CENTER)
            verify_btn.connect("clicked", self._on_verify_backup, b["id"])
            row.add_suffix(verify_btn)

            # Restore Button
            restore_btn = Gtk.Button(label="Restore...")
            restore_btn.set_valign(Gtk.Align.CENTER)
            restore_btn.connect("clicked", self._on_restore_backup, b["backup_file"])
            row.add_suffix(restore_btn)

            self.history_box.append(row)

    def _on_start_backup(self, button):
        name = self.name_entry_row.get_text().strip() or "backup"
        src = str(Path.home() / "Documents")
        dest = str(BACKUP_DIR_DEFAULT)

        # Create dummy Documents if doesn't exist yet
        Path(src).mkdir(parents=True, exist_ok=True)
        Path(dest).mkdir(parents=True, exist_ok=True)

        try:
            res = self.service.create_backup(
                source_paths=[src],
                destination_dir=dest,
                backup_name=name,
                fmt="tar.gz"
            )
            mb = round(res["size_bytes"] / (1024**2), 2)
            self.status_label.set_text(f"Backup created successfully!\nFile: {res['backup_file']}\nSize: {mb} MB\nSHA-256: {res['sha256'][:16]}...")
            self.refresh_history()
        except Exception as e:
            self.status_label.set_text(f"Backup failed: {str(e)}")

    def _on_verify_backup(self, button, backup_id: int):
        v = self.service.verify_integrity(backup_id)
        dialog = Adw.MessageDialog.new(
            self.get_root(),
            "Integrity Verification Result",
            f"{v['message']}\n\nSHA-256: {v.get('computed_sha256', 'N/A')}"
        )
        dialog.add_response("ok", "OK")
        dialog.present()

    def _on_restore_backup(self, button, backup_path: str):
        restore_dir = str(Path.home() / "Restored_Files")
        dialog = Adw.MessageDialog.new(
            self.get_root(),
            "Confirm Restore",
            f"Restore contents of {Path(backup_path).name} to:\n{restore_dir}?\n\nExisting files will not be overwritten without notice."
        )
        dialog.add_response("cancel", "Cancel")
        dialog.add_response("restore", "Proceed Restore")
        dialog.set_response_appearance("restore", Adw.ResponseAppearance.SUGGESTED)

        def on_response(dlg, response):
            if response == "restore":
                try:
                    res = self.service.restore_backup(backup_path, restore_dir)
                    info = Adw.MessageDialog.new(
                        self.get_root(),
                        "Restore Completed",
                        f"Files restored successfully into {res['destination']}."
                    )
                    info.add_response("ok", "Done")
                    info.present()
                except Exception as e:
                    err = Adw.MessageDialog.new(self.get_root(), "Restore Failed", str(e))
                    err.add_response("ok", "Dismiss")
                    err.present()

        dialog.connect("response", on_response)
        dialog.present()
