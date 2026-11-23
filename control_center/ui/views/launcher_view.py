"""Application Launcher View: App grid/list, categories, favorites, search & execution."""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw
from control_center.services.app_launcher import AppLauncherService

class LauncherView(Adw.PreferencesPage):
    def __init__(self, service: AppLauncherService):
        super().__init__()
        self.set_title("Application Launcher")
        self.set_icon_name("system-search-symbolic")
        self.service = service
        self.current_category = "All"
        self._build_ui()

    def _build_ui(self):
        # Search & Filter Group
        self.search_group = Adw.PreferencesGroup(title="Search Applications", description="Instant index across system and flatpak desktop apps")
        self.add(self.search_group)

        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Type application name, e.g. Terminal, Files, Settings...")
        self.search_entry.connect("search-changed", self._on_search_changed)
        self.search_group.add(self.search_entry)

        # Category Filter Row
        self.cat_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.cat_box.set_margin_top(8)
        self.cat_box.set_margin_bottom(8)
        self.search_group.add(self.cat_box)

        categories = ["All", "Favorites", "Development", "System", "Internet", "Office", "Utilities"]
        for cat in categories:
            btn = Gtk.Button(label=cat)
            btn.add_css_class("flat")
            btn.connect("clicked", self._on_category_clicked, cat)
            self.cat_box.append(btn)

        # Applications List Group
        self.apps_group = Adw.PreferencesGroup(title="Installed Applications")
        self.add(self.apps_group)

        self.apps_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.apps_group.add(self.apps_box)

        self.refresh_apps()

    def _on_search_changed(self, entry):
        self.refresh_apps()

    def _on_category_clicked(self, button, cat: str):
        self.current_category = cat
        self.refresh_apps()

    def refresh_apps(self):
        while child := self.apps_box.get_first_child():
            self.apps_box.remove(child)

        query = self.search_entry.get_text()
        apps = self.service.search_apps(query=query, category=self.current_category)

        if not apps:
            empty_row = Adw.ActionRow(title="No Applications Found", subtitle="Try a different search term or category.")
            self.apps_box.append(empty_row)
            return

        for app in apps[:40]:  # render top 40 for responsiveness
            row = Adw.ActionRow()
            row.set_title(app["name"])
            subtitle = app["comment"] or app["generic_name"] or app["main_category"]
            row.set_subtitle(subtitle[:90])

            # Try to set icon
            icon_img = Gtk.Image.new_from_icon_name(app.get("icon", "application-x-executable"))
            icon_img.set_pixel_size(28)
            row.add_prefix(icon_img)

            # Favorite Button
            fav_icon = "starred-symbolic" if app["is_favorite"] else "non-starred-symbolic"
            fav_btn = Gtk.Button.new_from_icon_name(fav_icon)
            fav_btn.set_valign(Gtk.Align.CENTER)
            fav_btn.add_css_class("flat")
            fav_btn.connect("clicked", self._on_toggle_fav, app["id"])
            row.add_suffix(fav_btn)

            # Launch Button
            launch_btn = Gtk.Button(label="Open")
            launch_btn.add_css_class("suggested-action")
            launch_btn.set_valign(Gtk.Align.CENTER)
            launch_btn.connect("clicked", self._on_launch_app, app["id"])
            row.add_suffix(launch_btn)

            self.apps_box.append(row)

    def _on_toggle_fav(self, button, app_id: str):
        is_fav = self.service.toggle_favorite(app_id)
        button.set_icon_name("starred-symbolic" if is_fav else "non-starred-symbolic")
        if self.current_category == "Favorites":
            self.refresh_apps()

    def _on_launch_app(self, button, app_id: str):
        ok, msg = self.service.launch_app(app_id)
        if not ok:
            dlg = Adw.MessageDialog.new(self.get_root(), "Launch Error", msg)
            dlg.add_response("ok", "Dismiss")
            dlg.present()
