"""Network Monitor View: Real-time throughput, session data counters & interface inspect."""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, GLib
from control_center.services.network_monitor import NetworkMonitorService

class NetworkView(Adw.PreferencesPage):
    def __init__(self, service: NetworkMonitorService):
        super().__init__()
        self.set_title("Network Monitor")
        self.set_icon_name("network-wireless-symbolic")
        self.service = service
        self.timer_id = None
        self._build_ui()

    def _build_ui(self):
        # Throughput Group
        self.speed_group = Adw.PreferencesGroup(title="Live Network Activity", description="Real-time bandwidth usage and session data counters")
        self.add(self.speed_group)

        self.status_row = Adw.ActionRow(title="Internet Connection Status")
        self.status_badge = Gtk.Label(label="ONLINE")
        self.status_badge.add_css_class("stat-badge")
        self.status_badge.add_css_class("badge-success")
        self.status_badge.set_valign(Gtk.Align.CENTER)
        self.status_row.add_suffix(self.status_badge)
        self.speed_group.add(self.status_row)

        self.down_row = Adw.ActionRow(title="Download Throughput")
        self.down_label = Gtk.Label(label="0.0 KB/s")
        self.down_label.add_css_class("card-title")
        self.down_label.set_valign(Gtk.Align.CENTER)
        self.down_row.add_suffix(self.down_label)
        self.speed_group.add(self.down_row)

        self.up_row = Adw.ActionRow(title="Upload Throughput")
        self.up_label = Gtk.Label(label="0.0 KB/s")
        self.up_label.add_css_class("card-title")
        self.up_label.set_valign(Gtk.Align.CENTER)
        self.up_row.add_suffix(self.up_label)
        self.speed_group.add(self.up_row)

        self.session_row = Adw.ActionRow(title="Session Data Transferred")
        self.session_row.set_subtitle("Total data downloaded and uploaded during current session")
        self.session_label = Gtk.Label(label="↓ 0.0 MB  ↑ 0.0 MB")
        self.session_label.set_valign(Gtk.Align.CENTER)
        self.session_row.add_suffix(self.session_label)
        self.speed_group.add(self.session_row)

        # Interfaces Group
        self.iface_group = Adw.PreferencesGroup(title="Network Hardware & Interfaces", description="Physical and virtual network adapters")
        self.add(self.iface_group)

        self.refresh()

    def refresh(self):
        # Update metrics
        m = self.service.get_realtime_metrics()
        self.status_badge.set_text("ONLINE" if m["is_online"] else "OFFLINE")
        self.status_row.set_subtitle("Active default route connected" if m["is_online"] else "No internet route")
        
        self.down_label.set_text(f"↓ {m['download_speed_kb']} KB/s")
        self.up_label.set_text(f"↑ {m['upload_speed_kb']} KB/s")
        self.session_label.set_text(f"↓ {m['session_download_mb']} MB   ↑ {m['session_upload_mb']} MB")

        # Update interfaces
        ifaces = self.service.get_interfaces()
        # Only populate iface_group once or if empty
        if not self.iface_group.get_first_child():
            for iface in ifaces:
                row = Adw.ActionRow()
                row.set_title(f"{iface['name']} ({iface['type']})")
                row.set_subtitle(f"IPv4: {iface['ipv4']} • MAC: {iface['mac']}")
                
                badge = Gtk.Label(label="UP" if iface["is_up"] else "DOWN")
                badge.add_css_class("stat-badge")
                badge.add_css_class("badge-success" if iface["is_up"] else "badge-warning")
                badge.set_valign(Gtk.Align.CENTER)
                row.add_suffix(badge)
                
                self.iface_group.add(row)

    def start_polling(self):
        if not self.timer_id:
            self.timer_id = GLib.timeout_add_seconds(2, self._on_tick)

    def stop_polling(self):
        if self.timer_id:
            GLib.source_remove(self.timer_id)
            self.timer_id = None

    def _on_tick(self):
        self.refresh()
        return True
