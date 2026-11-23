"""Main Application Window with macOS / GNOME System Settings inspired layout."""

from pathlib import Path
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, Gdk

from control_center.config import APP_NAME, APP_VERSION
from control_center.services import (
    SystemMonitorService,
    BatteryHealthService,
    StorageAnalyzerService,
    SystemMaintenanceService,
    BackupManagerService,
    ClipboardService,
    AppLauncherService,
    NetworkMonitorService
)
from control_center.ui.views import (
    MonitorView,
    BatteryView,
    StorageView,
    MaintenanceView,
    BackupView,
    ClipboardView,
    LauncherView,
    NetworkView,
    AboutView
)

class MainWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application):
        super().__init__(application=app)
        self.set_title(APP_NAME)
        self.set_default_size(980, 680)

        # Initialize backend services
        self.monitor_svc = SystemMonitorService()
        self.battery_svc = BatteryHealthService()
        self.storage_svc = StorageAnalyzerService()
        self.maint_svc = SystemMaintenanceService()
        self.backup_svc = BackupManagerService()
        self.clipboard_svc = ClipboardService()
        self.launcher_svc = AppLauncherService()
        self.network_svc = NetworkMonitorService()

        self._load_styles()
        self._build_ui()

    def _load_styles(self):
        css_file = Path(__file__).parent / "style.css"
        if css_file.exists():
            provider = Gtk.CssProvider()
            provider.load_from_path(str(css_file))
            display = Gdk.Display.get_default()
            if display:
                Gtk.StyleContext.add_provider_for_display(
                    display,
                    provider,
                    Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
                )

    def _build_ui(self):
        # Main split view / container
        self.split_view = Adw.NavigationSplitView()
        self.split_view.set_min_sidebar_width(240)
        self.split_view.set_max_sidebar_width(280)

        # --- Sidebar ---
        sidebar_page = Adw.NavigationPage.new(self._create_sidebar(), "Utilities")
        self.split_view.set_sidebar(sidebar_page)

        # --- Content View Stack ---
        self.content_stack = Adw.ViewStack()

        # Instantiate Views
        self.monitor_view = MonitorView(self.monitor_svc)
        self.battery_view = BatteryView(self.battery_svc)
        self.storage_view = StorageView(self.storage_svc)
        self.maint_view = MaintenanceView(self.maint_svc)
        self.backup_view = BackupView(self.backup_svc)
        self.clipboard_view = ClipboardView(self.clipboard_svc)
        self.launcher_view = LauncherView(self.launcher_svc)
        self.network_view = NetworkView(self.network_svc)
        self.about_view = AboutView()

        # Add to stack
        self.content_stack.add_titled_with_icon(self.monitor_view, "monitor", "System Monitor", "utilities-system-monitor-symbolic")
        self.content_stack.add_titled_with_icon(self.battery_view, "battery", "Battery Health", "battery-level-80-symbolic")
        self.content_stack.add_titled_with_icon(self.storage_view, "storage", "Storage Analyzer", "drive-harddisk-symbolic")
        self.content_stack.add_titled_with_icon(self.maint_view, "maint", "System Maintenance", "system-run-symbolic")
        self.content_stack.add_titled_with_icon(self.backup_view, "backup", "Backup Assistant", "document-save-symbolic")
        self.content_stack.add_titled_with_icon(self.clipboard_view, "clipboard", "Clipboard Manager", "edit-paste-symbolic")
        self.content_stack.add_titled_with_icon(self.launcher_view, "launcher", "Application Launcher", "system-search-symbolic")
        self.content_stack.add_titled_with_icon(self.network_view, "network", "Network Monitor", "network-wireless-symbolic")
        self.content_stack.add_titled_with_icon(self.about_view, "about", "About & System", "help-about-symbolic")

        # Content Navigation Page
        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        
        # Header bar
        header = Adw.HeaderBar()
        self.title_widget = Adw.WindowTitle(title=APP_NAME, subtitle="Dell Latitude 7310 • Zorin OS")
        header.set_title_widget(self.title_widget)

        # Global Refresh Button
        refresh_btn = Gtk.Button.new_from_icon_name("view-refresh-symbolic")
        refresh_btn.set_tooltip_text("Refresh current view data")
        refresh_btn.connect("clicked", self._on_global_refresh)
        header.pack_end(refresh_btn)

        content_box.append(header)
        content_box.append(self.content_stack)

        content_page = Adw.NavigationPage.new(content_box, "Details")
        self.split_view.set_content(content_page)

        self.set_content(self.split_view)

        # Start live polling on background monitors
        self.monitor_view.start_polling()
        self.network_view.start_polling()

    def _create_sidebar(self) -> Gtk.Widget:
        sidebar_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        
        # Sidebar Header
        sidebar_header = Adw.HeaderBar()
        sidebar_header.set_show_title(False)
        sidebar_box.append(sidebar_header)

        # Sidebar Title
        header_label = Gtk.Label(label="UTILITIES SUITE")
        header_label.add_css_class("sidebar-heading")
        header_label.set_halign(Gtk.Align.START)
        sidebar_box.append(header_label)

        # ListBox navigation
        self.sidebar_list = Gtk.ListBox()
        self.sidebar_list.add_css_class("navigation-sidebar")
        self.sidebar_list.connect("row-selected", self._on_sidebar_row_selected)

        items = [
            ("monitor", "System Monitor", "utilities-system-monitor-symbolic"),
            ("battery", "Battery Health", "battery-level-80-symbolic"),
            ("storage", "Storage Analyzer", "drive-harddisk-symbolic"),
            ("maint", "Maintenance Center", "system-run-symbolic"),
            ("backup", "Backup Assistant", "document-save-symbolic"),
            ("clipboard", "Clipboard Manager", "edit-paste-symbolic"),
            ("launcher", "Application Launcher", "system-search-symbolic"),
            ("network", "Network Monitor", "network-wireless-symbolic"),
            ("about", "About & System", "help-about-symbolic"),
        ]

        for tag, title, icon_name in items:
            row = Adw.ActionRow(title=title)
            row.set_activatable(True)
            row.tag = tag
            icon = Gtk.Image.new_from_icon_name(icon_name)
            row.add_prefix(icon)
            self.sidebar_list.append(row)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        scrolled.set_child(self.sidebar_list)
        sidebar_box.append(scrolled)

        # Select first row by default
        first_row = self.sidebar_list.get_row_at_index(0)
        if first_row:
            self.sidebar_list.select_row(first_row)

        return sidebar_box

    def _on_sidebar_row_selected(self, listbox, row):
        if row and hasattr(row, 'tag'):
            self.content_stack.set_visible_child_name(row.tag)
            self.title_widget.set_subtitle(row.get_title())

    def _on_global_refresh(self, button):
        current_tag = self.content_stack.get_visible_child_name()
        if current_tag == "monitor":
            self.monitor_view.refresh()
        elif current_tag == "battery":
            self.battery_view.update_data(self.battery_svc.get_battery_details())
        elif current_tag == "storage":
            self.storage_view.refresh()
        elif current_tag == "maint":
            self.maint_view.refresh()
        elif current_tag == "backup":
            self.backup_view.refresh_history()
        elif current_tag == "clipboard":
            self.clipboard_view.refresh_clips()
        elif current_tag == "launcher":
            self.launcher_view.refresh_apps()
        elif current_tag == "network":
            self.network_view.refresh()
