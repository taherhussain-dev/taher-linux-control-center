"""UI Views Export."""

from control_center.ui.views.monitor_view import MonitorView
from control_center.ui.views.battery_view import BatteryView
from control_center.ui.views.storage_view import StorageView
from control_center.ui.views.maintenance_view import MaintenanceView
from control_center.ui.views.backup_view import BackupView
from control_center.ui.views.clipboard_view import ClipboardView
from control_center.ui.views.launcher_view import LauncherView
from control_center.ui.views.network_view import NetworkView
from control_center.ui.views.about_view import AboutView

__all__ = [
    "MonitorView",
    "BatteryView",
    "StorageView",
    "MaintenanceView",
    "BackupView",
    "ClipboardView",
    "LauncherView",
    "NetworkView",
    "AboutView"
]
