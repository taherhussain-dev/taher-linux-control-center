#!/usr/bin/env python3
"""
Taher Linux Control Center - Personal Linux Utilities Suite for Zorin OS
Author: Taher
"""

import sys
import os
import argparse
from pathlib import Path

# Ensure control_center package is on Python path
CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from control_center.config import APP_ID, APP_NAME, APP_VERSION, ensure_dirs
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

def run_cli_dashboard():
    """Prints a beautiful, rich terminal dashboard of all 8 utilities."""
    print("=" * 70)
    print(f"  {APP_NAME} v{APP_VERSION} (Terminal Dashboard)")
    print(f"  Target: Dell Latitude 7310 • Zorin OS 18.1")
    print("=" * 70)

    # 1. System Monitor
    mon = SystemMonitorService()
    cpu = mon.get_cpu_info()
    mem = mon.get_memory_info()
    temp = mon.get_cpu_temperature()
    uptime = mon.get_uptime_string()

    print("\n[1] SYSTEM PERFORMANCE")
    print(f"  CPU Usage:       {cpu['overall_percent']}% across {cpu['core_count']} logical cores")
    print(f"  RAM Usage:       {mem['ram']['percent']}% ({round(mem['ram']['used']/(1024**3), 2)} GB / {round(mem['ram']['total']/(1024**3), 2)} GB)")
    if mem['swap']['has_swap']:
        print(f"  Swap Space:      {mem['swap']['percent']}% ({round(mem['swap']['used']/(1024**3), 2)} GB / {round(mem['swap']['total']/(1024**3), 2)} GB)")
    else:
        print(f"  Swap Space:      NONE CONFIGURED (0 GB)")
    print(f"  CPU Temperature: {temp if temp is not None else 'Normal'} °C")
    print(f"  System Uptime:   {uptime}")

    # 2. Battery Health
    bat = BatteryHealthService()
    b = bat.get_battery_details()
    print("\n[2] BATTERY HEALTH MANAGER")
    if b.get("present"):
        print(f"  Model & Maker:   {b['model_name']} ({b['manufacturer']})")
        print(f"  Current Charge:  {b['capacity_percent']}% ({b['status']})")
        print(f"  Health Rating:   {b['health_percent']}% ({b['health_rating']})")
        print(f"  Full / Design:   {b['charge_full_mah']} mAh / {b['charge_design_mah']} mAh")
        print(f"  Discharge Rate:  ~{b['rate_watts']} W @ {b['voltage_v']} V")
    else:
        print("  Status: No internal battery detected.")

    # 3. Storage Analyzer
    storage = StorageAnalyzerService()
    st = storage.get_filesystem_overview()
    print("\n[3] STORAGE ANALYZER")
    print(f"  Primary Root:    {st['percent']}% used ({round(st['used_bytes']/(1024**3), 1)} GB used / {round(st['free_bytes']/(1024**3), 1)} GB free)")
    cats = storage.analyze_home_categories()
    cat_summary = ", ".join([f"{k}: {round(v['size_bytes']/(1024**2), 1)}MB" for k, v in list(cats.items())[:4]])
    print(f"  Home Categories: {cat_summary}")

    # 4. System Maintenance
    maint = SystemMaintenanceService()
    checks = maint.check_system_health()
    print("\n[4] SYSTEM HEALTH AUDIT")
    for c in checks:
        icon = "✓" if c["status"] == "ok" else "!"
        print(f"  [{icon}] {c['category']}: {c['title']}")

    # 5. Backup Assistant
    backup = BackupManagerService()
    b_list = backup.list_backups()
    print("\n[5] BACKUP ASSISTANT")
    print(f"  Cataloged Archives: {len(b_list)} backups registered in SQLite database")

    # 6. Clipboard Manager
    clip = ClipboardService()
    clips = clip.get_history(limit=5)
    print("\n[6] CLIPBOARD MANAGER")
    print(f"  Monitoring Active:  {clip.is_enabled()} (Local SQLite storage)")
    print(f"  Saved Entries:      {len(clips)} snippets")

    # 7. App Launcher
    launcher = AppLauncherService()
    apps = launcher.scan_applications()
    print("\n[7] APPLICATION LAUNCHER")
    print(f"  Indexed Apps:       {len(apps)} system & desktop applications detected")

    # 8. Network Monitor
    net = NetworkMonitorService()
    nm = net.get_realtime_metrics()
    ifaces = [i["name"] for i in net.get_interfaces() if i["is_up"]]
    print("\n[8] NETWORK MONITOR")
    print(f"  Status:             {'ONLINE' if nm['is_online'] else 'OFFLINE'} (Active: {', '.join(ifaces)})")
    print(f"  Live Speeds:        ↓ {nm['download_speed_kb']} KB/s   ↑ {nm['upload_speed_kb']} KB/s")
    print(f"  Session Transfer:   ↓ {nm['session_download_mb']} MB   ↑ {nm['session_upload_mb']} MB")
    print("\n" + "=" * 70)

def run_gui():
    """Boots the GTK 4 / Libadwaita graphical interface."""
    import gi
    gi.require_version('Gtk', '4.0')
    gi.require_version('Adw', '1')
    from gi.repository import Adw, Gio
    from control_center.ui.window import MainWindow

    class ControlCenterApp(Adw.Application):
        def __init__(self):
            super().__init__(
                application_id=APP_ID,
                flags=Gio.ApplicationFlags.FLAGS_NONE
            )

        def do_activate(self):
            win = self.props.active_window
            if not win:
                win = MainWindow(self)
            win.present()

    ensure_dirs()
    app = ControlCenterApp()
    return app.run(sys.argv)

def main():
    parser = argparse.ArgumentParser(description=f"{APP_NAME} - Modern Linux Utilities Suite for Zorin OS")
    parser.add_argument("--cli", action="store_true", help="Run dashboard in terminal mode")
    parser.add_argument("--test", action="store_true", help="Run integrated test suite")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} v{APP_VERSION}")
    args, unknown = parser.parse_known_args()

    if args.cli:
        run_cli_dashboard()
        return 0

    if args.test:
        import unittest
        loader = unittest.TestLoader()
        suite = loader.discover(str(CURRENT_DIR / "tests"))
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        return 0 if result.wasSuccessful() else 1

    # Check if graphical display is connected
    has_display = bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    if not has_display:
        print(f"\n[Notice] No graphical display detected (DISPLAY or WAYLAND_DISPLAY not set).")
        print("Launching in CLI Dashboard mode...\n")
        run_cli_dashboard()
        return 0

    try:
        return run_gui()
    except Exception as e:
        print(f"GUI launch error: {e}", file=sys.stderr)
        print("Falling back to CLI dashboard mode:\n", file=sys.stderr)
        run_cli_dashboard()
        return 1

if __name__ == "__main__":
    sys.exit(main())
