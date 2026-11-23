"""System Maintenance Center: Package updates, system health audit, and safe cleanup."""

import os
import shutil
import subprocess
from typing import Dict, List, Any
import psutil

class SystemMaintenanceService:
    def __init__(self):
        pass

    def check_system_health(self) -> List[Dict[str, Any]]:
        """Runs essential health checks across system subsystems."""
        checks = []

        # 1. Swap Space Check
        swap = psutil.swap_memory()
        if swap.total == 0:
            checks.append({
                "category": "Memory & Swap",
                "title": "No Active Swap Space",
                "status": "warning",
                "description": "System has 0B swap configured. On 8 GB RAM, heavy multitasking or compilations can cause out-of-memory freezing.",
                "recommendation": "Configure a 2 GB to 4 GB swap file."
            })
        else:
            checks.append({
                "category": "Memory & Swap",
                "title": f"Swap Configured ({round(swap.total / (1024**3), 1)} GB)",
                "status": "ok",
                "description": f"Swap is active ({swap.percent}% utilized).",
                "recommendation": "None needed."
            })

        # 2. Disk Space Check
        try:
            root_usage = psutil.disk_usage('/')
            if root_usage.percent > 85:
                checks.append({
                    "category": "Storage",
                    "title": f"Low Root Disk Space ({root_usage.percent}% used)",
                    "status": "warning",
                    "description": f"Root filesystem has only {round(root_usage.free / (1024**3), 1)} GB remaining.",
                    "recommendation": "Clean old package caches and unnecessary files."
                })
            else:
                checks.append({
                    "category": "Storage",
                    "title": f"Root Disk Space Healthy ({root_usage.percent}% used)",
                    "status": "ok",
                    "description": f"{round(root_usage.free / (1024**3), 1)} GB free available.",
                    "recommendation": "Healthy."
                })
        except Exception:
            pass

        # 3. Broken Packages Check
        try:
            dpkg_path = shutil.which('dpkg')
            if dpkg_path:
                res = subprocess.run([dpkg_path, '--audit'], capture_output=True, text=True, timeout=5)
                if res.stdout.strip():
                    checks.append({
                        "category": "Packages",
                        "title": "Unfinished Package Installations Detected",
                        "status": "warning",
                        "description": "dpkg reported partially configured packages.",
                        "recommendation": "Run 'sudo dpkg --configure -a' to finalize."
                    })
                else:
                    checks.append({
                        "category": "Packages",
                        "title": "Package Manager Database Healthy",
                        "status": "ok",
                        "description": "No unconfigured or broken packages detected.",
                        "recommendation": "None."
                    })
        except Exception:
            pass

        # 4. Failed system services
        try:
            sysctl_path = shutil.which('systemctl')
            if sysctl_path:
                res = subprocess.run([sysctl_path, '--failed', '--no-legend', '--plain'], capture_output=True, text=True, timeout=5)
                failed_lines = [l.strip() for l in res.stdout.splitlines() if l.strip()]
                if failed_lines:
                    checks.append({
                        "category": "Services",
                        "title": f"{len(failed_lines)} Failed System Service(s)",
                        "status": "warning",
                        "description": f"Failed units: {', '.join([l.split()[0] for l in failed_lines[:3]])}",
                        "recommendation": "Inspect unit logs with journalctl -u <service>."
                    })
                else:
                    checks.append({
                        "category": "Services",
                        "title": "System Services Healthy",
                        "status": "ok",
                        "description": "All systemd units are running smoothly without errors.",
                        "recommendation": "None."
                    })
        except Exception:
            pass

        return checks

    def check_updates(self) -> Dict[str, Any]:
        """Checks for pending updates across APT and Flatpak without modifying anything."""
        updates = {
            "apt": {"count": 0, "packages": []},
            "flatpak": {"count": 0, "packages": []},
            "snap": {"count": 0, "packages": []}
        }

        # Check APT (using apt list --upgradable)
        apt_path = shutil.which('apt')
        if apt_path:
            try:
                res = subprocess.run(['apt', 'list', '--upgradable'], capture_output=True, text=True, timeout=8)
                lines = res.stdout.splitlines()
                # Skip header 'Listing...'
                upgradables = [line for line in lines if '/' in line and not line.startswith('Listing')]
                pkg_names = [line.split('/')[0] for line in upgradables]
                updates["apt"]["count"] = len(pkg_names)
                updates["apt"]["packages"] = pkg_names[:25]
            except Exception:
                pass

        # Check Flatpak updates
        flatpak_path = shutil.which('flatpak')
        if flatpak_path:
            try:
                res = subprocess.run([flatpak_path, 'remote-ls', '--updates'], capture_output=True, text=True, timeout=8)
                flines = [l.strip() for l in res.stdout.splitlines() if l.strip()]
                updates["flatpak"]["count"] = len(flines)
                updates["flatpak"]["packages"] = flines[:20]
            except Exception:
                pass

        return updates

    def get_maintenance_tasks(self) -> List[Dict[str, Any]]:
        """Returns safe maintenance recommendations with dry-run previews."""
        tasks = [
            {
                "id": "apt_cache",
                "title": "Clean APT Package Download Cache",
                "description": "Removes cached .deb package archives from /var/cache/apt/archives to recover disk space.",
                "command_preview": "sudo apt clean",
                "requires_root": True,
                "safe": True
            },
            {
                "id": "apt_autoremove",
                "title": "Remove Obsolete Dependencies (Autoremove)",
                "description": "Removes orphaned packages and old Linux kernels that are no longer required by any installed application.",
                "command_preview": "sudo apt autoremove --purge",
                "requires_root": True,
                "safe": True
            },
            {
                "id": "journal_vacuum",
                "title": "Trim Systemd Journal Logs",
                "description": "Retains system log history while freeing space occupied by logs older than 7 days.",
                "command_preview": "sudo journalctl --vacuum-time=7d",
                "requires_root": True,
                "safe": True
            },
            {
                "id": "flatpak_unused",
                "title": "Remove Unused Flatpak Runtimes",
                "description": "Removes old Flatpak runtimes and SDKs that no current application depends on.",
                "command_preview": "flatpak uninstall --unused",
                "requires_root": False,
                "safe": True
            }
        ]
        return tasks
