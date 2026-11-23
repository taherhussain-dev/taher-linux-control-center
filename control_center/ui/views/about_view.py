"""About & Settings View: System specs, theme preferences and project credits."""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw
from control_center.config import APP_NAME, APP_VERSION, APP_DESCRIPTION

class AboutView(Adw.PreferencesPage):
    def __init__(self):
        super().__init__()
        self.set_title("About & System")
        self.set_icon_name("help-about-symbolic")
        self._build_ui()

    def _build_ui(self):
        # Appearance Group
        self.theme_group = Adw.PreferencesGroup(title="Interface Appearance", description="Customize dark, light or system desktop theme")
        self.add(self.theme_group)

        self.theme_row = Adw.ComboRow(title="Application Theme")
        model = Gtk.StringList.new(["Follow System (Zorin Default)", "Always Dark", "Always Light"])
        self.theme_row.set_model(model)
        self.theme_row.connect("notify::selected", self._on_theme_changed)
        self.theme_group.add(self.theme_row)

        # Hardware Specifications Group
        self.hw_group = Adw.PreferencesGroup(title="Device Hardware Profile", description="Detected laptop hardware configuration")
        self.add(self.hw_group)

        self._add_info_row(self.hw_group, "Device Model", "Dell Latitude 7310 (Notebook)")
        self._add_info_row(self.hw_group, "Processor", "Intel(R) Core(TM) i5-10310U @ 1.70GHz (4 Cores / 8 Threads)")
        self._add_info_row(self.hw_group, "Installed Memory", "8 GB LPDDR4 RAM (7.4 GiB Usable)")
        self._add_info_row(self.hw_group, "Internal Storage", "256 GB NVMe SSD (M.2 PCIe)")
        self._add_info_row(self.hw_group, "Graphics Adapter", "Intel CometLake-U GT2 [UHD Graphics]")

        # Operating System Profile Group
        self.os_group = Adw.PreferencesGroup(title="Operating System Profile", description="Base distribution and runtime environment")
        self.add(self.os_group)

        self._add_info_row(self.os_group, "Operating System", "Zorin OS 18.1 (Noble Numbat 24.04 LTS)")
        self._add_info_row(self.os_group, "Linux Kernel", "7.0.0-43-generic (x86_64)")
        self._add_info_row(self.os_group, "Desktop Framework", "GTK 4 & Libadwaita 1.5 (Wayland Native)")
        self._add_info_row(self.os_group, "Python Runtime", "Python 3.12.3 (64-bit)")

        # Application Info Group
        self.app_group = Adw.PreferencesGroup(title="About This Application")
        self.add(self.app_group)

        self._add_info_row(self.app_group, "Application", f"{APP_NAME} v{APP_VERSION}")
        self._add_info_row(self.app_group, "Description", APP_DESCRIPTION)
        self._add_info_row(self.app_group, "Built For", "Taher's Personal Zorin OS System")

    def _add_info_row(self, group: Adw.PreferencesGroup, title: str, subtitle: str):
        row = Adw.ActionRow(title=title, subtitle=subtitle)
        group.add(row)

    def _on_theme_changed(self, combo_row, param):
        idx = combo_row.get_selected()
        style_mgr = Adw.StyleManager.get_default()
        if idx == 0:
            style_mgr.set_color_scheme(Adw.ColorScheme.DEFAULT)
        elif idx == 1:
            style_mgr.set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        elif idx == 2:
            style_mgr.set_color_scheme(Adw.ColorScheme.FORCE_LIGHT)
