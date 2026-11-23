"""Battery Health Manager View: Battery health, charging rates & Dell Latitude battery care tips."""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw
from control_center.services.battery_health import BatteryHealthService

class BatteryView(Adw.PreferencesPage):
    def __init__(self, service: BatteryHealthService):
        super().__init__()
        self.set_title("Battery Health")
        self.set_icon_name("battery-level-80-symbolic")
        self.service = service
        self._build_ui()

    def _build_ui(self):
        details = self.service.get_battery_details()

        # Primary Status Group
        self.status_group = Adw.PreferencesGroup(title="Battery Overview", description="Hardware telemetry from sysfs power supply")
        self.add(self.status_group)

        # Level Row
        self.level_row = Adw.ActionRow(title="Current Charge Level")
        self.level_bar = Gtk.ProgressBar()
        self.level_bar.set_valign(Gtk.Align.CENTER)
        self.level_bar.set_size_request(160, -1)
        self.level_bar.set_show_text(True)
        self.level_row.add_suffix(self.level_bar)
        self.status_group.add(self.level_row)

        # Health Row
        self.health_row = Adw.ActionRow(title="Battery Health Rating")
        self.health_badge = Gtk.Label()
        self.health_badge.add_css_class("stat-badge")
        self.health_badge.set_valign(Gtk.Align.CENTER)
        self.health_row.add_suffix(self.health_badge)
        self.status_group.add(self.health_row)

        # Technical Details Group
        self.tech_group = Adw.PreferencesGroup(title="Technical Hardware Specifications")
        self.add(self.tech_group)

        self.power_row = Adw.ActionRow(title="Power Draw / Charging Rate")
        self.tech_group.add(self.power_row)

        self.voltage_row = Adw.ActionRow(title="Operating Voltage")
        self.tech_group.add(self.voltage_row)

        self.cap_row = Adw.ActionRow(title="Capacity Comparison (Full vs Design)")
        self.tech_group.add(self.cap_row)

        self.hardware_row = Adw.ActionRow(title="Battery Model & Manufacturer")
        self.tech_group.add(self.hardware_row)

        self.cycle_row = Adw.ActionRow(title="Charge Cycles")
        self.tech_group.add(self.cycle_row)

        # Recommendations Group
        self.recs_group = Adw.PreferencesGroup(title="Dell Latitude Longevity Guide", description="Hardware care recommendations to maximize battery life")
        self.add(self.recs_group)

        recs = self.service.get_care_recommendations(details)
        for r in recs:
            row = Adw.ExpanderRow()
            row.set_title(r["title"])
            row.set_subtitle("Tap to expand recommendation")
            content_label = Gtk.Label(label=r["text"])
            content_label.set_wrap(True)
            content_label.set_margin_top(12)
            content_label.set_margin_bottom(12)
            content_label.set_margin_start(16)
            content_label.set_margin_end(16)
            row.add_row(content_label)
            self.recs_group.add(row)

        self.update_data(details)

    def update_data(self, details: dict):
        if not details.get("present"):
            self.level_row.set_subtitle("No battery detected.")
            return

        pct = details["capacity_percent"]
        self.level_bar.set_fraction(pct / 100.0)
        self.level_bar.set_text(f"{pct}%")
        self.level_row.set_subtitle(f"Status: {details['status']}")

        # Health
        hp = details["health_percent"]
        rating = details["health_rating"]
        self.health_row.set_subtitle(f"{hp}% of original factory capacity retained")
        self.health_badge.set_text(f"{rating} ({hp}%)")
        self.health_badge.add_css_class("badge-success" if hp >= 85 else "badge-warning")

        # Technical
        status_word = "Discharging at" if details["status"] == "Discharging" else "Charging at"
        self.power_row.set_subtitle(f"{status_word} ~{details['rate_watts']} W")
        self.voltage_row.set_subtitle(f"{details['voltage_v']} V")
        self.cap_row.set_subtitle(f"{details['charge_full_mah']} mAh full / {details['charge_design_mah']} mAh design")
        self.hardware_row.set_subtitle(f"{details['model_name']} ({details['manufacturer']}) • {details['technology']}")
        self.cycle_row.set_subtitle(str(details["cycle_count"]))
