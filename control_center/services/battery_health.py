"""Battery Health Manager Service: Sysfs inspection, health rating & battery care recommendations."""

import os
import glob
from typing import Dict, Any, List

class BatteryHealthService:
    def __init__(self):
        self._battery_path = self._find_primary_battery()

    def _find_primary_battery(self) -> str:
        for b in sorted(glob.glob('/sys/class/power_supply/BAT*')):
            if os.path.exists(os.path.join(b, 'type')):
                with open(os.path.join(b, 'type')) as f:
                    if f.read().strip() == 'Battery':
                        return b
        # Fallback to any power supply with type Battery
        for ps in glob.glob('/sys/class/power_supply/*'):
            t_file = os.path.join(ps, 'type')
            if os.path.exists(t_file):
                try:
                    with open(t_file) as f:
                        if f.read().strip() == 'Battery':
                            return ps
                except Exception:
                    pass
        return ""

    def is_battery_present(self) -> bool:
        return bool(self._battery_path and os.path.exists(self._battery_path))

    def _read_prop(self, prop: str, default: str = "") -> str:
        if not self._battery_path:
            return default
        p = os.path.join(self._battery_path, prop)
        if os.path.exists(p):
            try:
                with open(p, 'r') as f:
                    return f.read().strip()
            except Exception:
                pass
        return default

    def _read_int_prop(self, prop: str, default: int = 0) -> int:
        val = self._read_prop(prop)
        try:
            return int(val)
        except (ValueError, TypeError):
            return default

    def get_battery_details(self) -> Dict[str, Any]:
        """Reads detailed battery hardware data from sysfs."""
        if not self.is_battery_present():
            return {
                "present": False,
                "message": "No internal battery detected (Desktop or unsupported hardware)."
            }

        status = self._read_prop("status", "Unknown")
        capacity = self._read_int_prop("capacity", 0)
        model_name = self._read_prop("model_name", "Standard Li-ion")
        manufacturer = self._read_prop("manufacturer", "OEM")
        technology = self._read_prop("technology", "Li-ion")

        # Capacity can be reported in charge (uAh) or energy (uWh)
        charge_full = self._read_int_prop("charge_full") or self._read_int_prop("energy_full")
        charge_design = self._read_int_prop("charge_full_design") or self._read_int_prop("energy_full_design")
        charge_now = self._read_int_prop("charge_now") or self._read_int_prop("energy_now")

        # Health calculation
        health_percent = 100.0
        if charge_design > 0 and charge_full > 0:
            health_percent = round(min(100.0, (charge_full / charge_design) * 100.0), 1)

        # Voltage (uV to V)
        voltage_uv = self._read_int_prop("voltage_now")
        voltage_v = round(voltage_uv / 1_000_000.0, 2) if voltage_uv > 0 else 0.0

        # Current & Power rate
        current_ua = self._read_int_prop("current_now")
        power_uw = self._read_int_prop("power_now")

        rate_watts = 0.0
        if power_uw > 0:
            rate_watts = round(power_uw / 1_000_000.0, 2)
        elif current_ua > 0 and voltage_uv > 0:
            rate_watts = round((current_ua * voltage_uv) / 1_000_000_000_000.0, 2)

        # Cycle count
        cycle_count = self._read_int_prop("cycle_count", -1)

        # Health assessment rating
        if health_percent >= 90:
            health_rating = "Excellent"
            health_color = "success"
        elif health_percent >= 75:
            health_rating = "Good"
            health_color = "accent"
        elif health_percent >= 50:
            health_rating = "Fair (Degraded)"
            health_color = "warning"
        else:
            health_rating = "Poor (Service Recommended)"
            health_color = "destructive"

        return {
            "present": True,
            "status": status,
            "capacity_percent": capacity,
            "health_percent": health_percent,
            "health_rating": health_rating,
            "health_color": health_color,
            "charge_full_mah": round(charge_full / 1000.0, 1) if charge_full > 0 else 0,
            "charge_design_mah": round(charge_design / 1000.0, 1) if charge_design > 0 else 0,
            "charge_now_mah": round(charge_now / 1000.0, 1) if charge_now > 0 else 0,
            "voltage_v": voltage_v,
            "rate_watts": rate_watts,
            "cycle_count": cycle_count if cycle_count >= 0 else "Not reported by Dell UEFI",
            "model_name": model_name,
            "manufacturer": manufacturer,
            "technology": technology
        }

    def get_care_recommendations(self, details: Dict[str, Any]) -> List[Dict[str, str]]:
        """Provides actionable battery longevity advice tailored for Dell Latitude laptops."""
        recommendations = [
            {
                "title": "Optimal 20% - 80% Charge Cycle",
                "text": "For daily plugged-in desk use, keeping lithium-ion batteries between 20% and 80% reduces electrode stress and significantly extends lifespan."
            },
            {
                "title": "Dell Thermal & Airflow Management",
                "text": "Keep your Latitude 7310 ventilation vents unobstructed on flat surfaces. Excessive heat during heavy tasks is the primary cause of accelerated chemical aging."
            },
            {
                "title": "Avoid Deep 0% Discharges",
                "text": "Recharge before your battery drops below 10%. Complete zero-percent discharges place excessive strain on the battery controller."
            },
            {
                "title": "Firmware & Dell BIOS Power Profiles",
                "text": "Your Latitude 7310 supports Dell Power Manager profiles (Standard, ExpressCharge, Primarily AC Use) in UEFI BIOS. Choose 'Primarily AC' if usually plugged in."
            }
        ]

        health_pct = details.get("health_percent", 100.0)
        if health_pct < 60.0:
            recommendations.insert(0, {
                "title": "Battery Replacement Advice",
                "text": f"Your battery health is currently at {health_pct}%. Consider ordering a genuine Dell replacement battery if mobility and runtime are essential."
            })

        return recommendations
