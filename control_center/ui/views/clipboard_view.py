"""Clipboard Manager View: History list, instant search, copy back, delete & privacy toggle."""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, Gdk
from control_center.services.clipboard_service import ClipboardService

class ClipboardView(Adw.PreferencesPage):
    def __init__(self, service: ClipboardService):
        super().__init__()
        self.set_title("Clipboard Manager")
        self.set_icon_name("edit-paste-symbolic")
        self.service = service
        self._build_ui()

    def _build_ui(self):
        # Privacy & Controls Group
        self.control_group = Adw.PreferencesGroup(
            title="Privacy & Monitoring Controls",
            description="Control clipboard tracking. Disabled by default to protect sensitive credentials."
        )
        self.add(self.control_group)

        self.toggle_row = Adw.SwitchRow(title="Active Clipboard Monitoring", subtitle="Record copied text snippets into local encrypted SQLite database")
        self.toggle_row.set_active(self.service.is_enabled())
        self.toggle_row.connect("notify::active", self._on_toggle_active)
        self.control_group.add(self.toggle_row)

        self.clear_all_btn = Gtk.Button(label="Clear Entire History")
        self.clear_all_btn.add_css_class("destructive-action")
        self.clear_all_btn.set_halign(Gtk.Align.END)
        self.clear_all_btn.connect("clicked", self._on_clear_all_clicked)
        self.control_group.add(self.clear_all_btn)

        # Search Group
        self.search_group = Adw.PreferencesGroup(title="Clipboard History")
        self.add(self.search_group)

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Search copied snippets...")
        self.search_entry.connect("search-changed", self._on_search_changed)
        self.search_group.add(self.search_entry)

        # Clips list box
        self.clips_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.search_group.add(self.clips_box)

        self.refresh_clips()

    def _on_toggle_active(self, row, param):
        is_active = row.get_active()
        self.service.set_enabled(is_active)

    def _on_search_changed(self, entry):
        self.refresh_clips(entry.get_text())

    def refresh_clips(self, query: str = ""):
        while child := self.clips_box.get_first_child():
            self.clips_box.remove(child)

        clips = self.service.get_history(query=query, limit=30)
        if not clips:
            empty_row = Adw.ActionRow(
                title="Clipboard History Empty",
                subtitle="Ensure monitoring is toggled ON above. Any text you copy in Zorin OS will appear here."
            )
            self.clips_box.append(empty_row)
            return

        for clip in clips:
            row = Adw.ActionRow()
            row.set_title(clip["preview"])
            row.set_subtitle(f"{clip['char_count']} chars • {clip['timestamp']}")

            # Copy Back Button
            copy_btn = Gtk.Button(label="Copy Again")
            copy_btn.set_valign(Gtk.Align.CENTER)
            copy_btn.connect("clicked", self._on_copy_back, clip["content"])
            row.add_suffix(copy_btn)

            # Delete Button
            del_btn = Gtk.Button.new_from_icon_name("user-trash-symbolic")
            del_btn.set_valign(Gtk.Align.CENTER)
            del_btn.add_css_class("flat")
            del_btn.connect("clicked", self._on_delete_clip, clip["id"])
            row.add_suffix(del_btn)

            self.clips_box.append(row)

    def _on_copy_back(self, button, content: str):
        display = Gdk.Display.get_default()
        if display:
            clipboard = display.get_clipboard()
            clipboard.set(content)

    def _on_delete_clip(self, button, clip_id: int):
        self.service.delete_entry(clip_id)
        self.refresh_clips(self.search_entry.get_text())

    def _on_clear_all_clicked(self, button):
        dialog = Adw.MessageDialog.new(
            self.get_root(),
            "Clear Clipboard History?",
            "This will delete all saved text snippets permanently from your local SQLite database."
        )
        dialog.add_response("cancel", "Cancel")
        dialog.add_response("clear", "Delete All")
        dialog.set_response_appearance("clear", Adw.ResponseAppearance.DESTRUCTIVE)

        def on_response(dlg, response):
            if response == "clear":
                self.service.clear_all_history()
                self.refresh_clips()

        dialog.connect("response", on_response)
        dialog.present()
