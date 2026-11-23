"""System Monitor View: Live dashboard for CPU, RAM, Swap, Disk, Thermals, Network & Processes."""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, GLib
from control_center.services.system_monitor import SystemMonitorService

class MonitorView(Adw.PreferencesPage):
    def __init__(self, service: SystemMonitorService):
        super().__init__()
        self.set_title("System Monitor")
        self.set_icon_name("utilities-system-monitor-symbolic")
        self.service = service
        self.timer_id = None

        self._build_ui()

    def _build_ui(self):
        # Quick Overview Hero Group
        self.hero_group = Adw.PreferencesGroup(title="System Performance", description="Live hardware metrics refreshed every 2 seconds")
        self.add(self.hero_group)

        # CPU Row
        self.cpu_row = Adw.ActionRow(title="Processor (CPU)", subtitle="Intel Core i5-10310U")
        self.cpu_bar = Gtk.ProgressBar()
        self.cpu_bar.set_valign(Gtk.Align.CENTER)
        self.cpu_bar.set_size_request(160, -1)
        self.cpu_bar.set_show_text(True)
        self.cpu_row.add_suffix(self.cpu_bar)
        self.hero_group.add(self.cpu_row)

        # RAM Row
        self.ram_row = Adw.ActionRow(title="Memory (RAM)", subtitle="8 GB System Memory")
        self.ram_bar = Gtk.ProgressBar()
        self.ram_bar.set_valign(Gtk.Align.CENTER)
        self.ram_bar.set_size_request(160, -1)
        self.ram_bar.set_show_text(True)
        self.ram_row.add_suffix(self.ram_bar)
        self.hero_group.add(self.ram_row)

        # Swap Row
        self.swap_row = Adw.ActionRow(title="Swap Memory", subtitle="Checking swap configuration...")
        self.swap_bar = Gtk.ProgressBar()
        self.swap_bar.set_valign(Gtk.Align.CENTER)
        self.swap_bar.set_size_request(160, -1)
        self.swap_bar.set_show_text(True)
        self.swap_row.add_suffix(self.swap_bar)
        self.hero_group.add(self.swap_row)

        # Hardware Environment Group
        self.env_group = Adw.PreferencesGroup(title="Environment & Hardware Status")
        self.add(self.env_group)

        self.temp_row = Adw.ActionRow(title="CPU Temperature", subtitle="Intel Package Sensor")
        self.temp_label = Gtk.Label(label="-- °C")
        self.temp_label.set_valign(Gtk.Align.CENTER)
        self.temp_row.add_suffix(self.temp_label)
        self.env_group.add(self.temp_row)

        self.uptime_row = Adw.ActionRow(title="System Uptime", subtitle="Time since last boot")
        self.uptime_label = Gtk.Label(label="--")
        self.uptime_label.set_valign(Gtk.Align.CENTER)
        self.uptime_row.add_suffix(self.uptime_label)
        self.env_group.add(self.uptime_row)

        self.net_row = Adw.ActionRow(title="Live Network Speed", subtitle="Combined interfaces")
        self.net_label = Gtk.Label(label="↓ 0.0 KB/s  ↑ 0.0 KB/s")
        self.net_label.set_valign(Gtk.Align.CENTER)
        self.net_row.add_suffix(self.net_label)
        self.env_group.add(self.net_row)

        # Running Processes Group
        self.proc_group = Adw.PreferencesGroup(title="Active Processes (Top Consumers)")
        self.add(self.proc_group)

        self.proc_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.proc_group.add(self.proc_box)

        # Initial data population
        self.refresh()

    def refresh(self):
        """Fetches latest metrics and updates UI controls."""
        try:
            # CPU
            cpu = self.service.get_cpu_info()
            cpu_pct = cpu["overall_percent"]
            self.cpu_bar.set_fraction(min(1.0, cpu_pct / 100.0))
            freq_str = f" @ {cpu['freq_mhz']} MHz" if cpu.get("freq_mhz") else ""
            self.cpu_bar.set_text(f"{cpu_pct}%")
            self.cpu_row.set_subtitle(f"{cpu['core_count']} Cores (8 Threads){freq_str}")

            # Memory
            mem = self.service.get_memory_info()
            ram = mem["ram"]
            ram_used_gb = round(ram["used"] / (1024**3), 2)
            ram_tot_gb = round(ram["total"] / (1024**3), 2)
            self.ram_bar.set_fraction(ram["percent"] / 100.0)
            self.ram_bar.set_text(f"{ram['percent']}%")
            self.ram_row.set_subtitle(f"{ram_used_gb} GB used of {ram_tot_gb} GB")

            # Swap
            swap = mem["swap"]
            if swap["has_swap"]:
                swap_used_gb = round(swap["used"] / (1024**3), 2)
                swap_tot_gb = round(swap["total"] / (1024**3), 2)
                self.swap_bar.set_fraction(swap["percent"] / 100.0)
                self.swap_bar.set_text(f"{swap['percent']}%")
                self.swap_row.set_subtitle(f"{swap_used_gb} GB used of {swap_tot_gb} GB")
            else:
                self.swap_bar.set_fraction(0.0)
                self.swap_bar.set_text("No Swap")
                self.swap_row.set_subtitle("0 GB active (Recommend creating a 4 GB swap file)")

            # Temperature
            temp = self.service.get_cpu_temperature()
            if temp is not None:
                self.temp_label.set_text(f"{temp} °C")
            else:
                self.temp_label.set_text("Normal")

            # Uptime
            self.uptime_label.set_text(self.service.get_uptime_string())

            # Network
            speeds = self.service.get_network_speed()
            self.net_label.set_text(f"↓ {speeds['download_kbps']} KB/s   ↑ {speeds['upload_kbps']} KB/s")

            # Processes
            self._update_processes()
        except Exception:
            pass

    def _update_processes(self):
        # Clear old process rows
        while child := self.proc_box.get_first_child():
            self.proc_box.remove(child)

        procs = self.service.get_top_processes(limit=8, sort_by="cpu")
        for p in procs:
            row = Adw.ActionRow()
            row.set_title(p["name"])
            row.set_subtitle(f"PID: {p['pid']} • User: {p['user']} • RAM: {p['memory_percent']}%")
            
            badge = Gtk.Label(label=f"{p['cpu_percent']}% CPU")
            badge.add_css_class("stat-badge")
            badge.add_css_class("badge-accent" if p["cpu_percent"] > 5 else "badge-success")
            badge.set_valign(Gtk.Align.CENTER)
            row.add_suffix(badge)
            
            self.proc_box.append(row)

    def start_polling(self):
        if not self.timer_id:
            self.timer_id = GLib.timeout_add_seconds(2, self._on_timer_tick)

    def stop_polling(self):
        if self.timer_id:
            GLib.source_remove(self.timer_id)
            self.timer_id = None

    def _on_timer_tick(self):
        self.refresh()
        return True
