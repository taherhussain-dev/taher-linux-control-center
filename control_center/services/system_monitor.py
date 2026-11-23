"""System Monitor Service: CPU, RAM, Swap, Disk, Thermals, Network, Processes & Uptime."""

import os
import time
import glob
import psutil
from typing import Dict, List, Any, Optional

class SystemMonitorService:
    def __init__(self):
        self._last_net_bytes_recv = 0
        self._last_net_bytes_sent = 0
        self._last_net_time = 0.0
        self._init_network_counters()

    def _init_network_counters(self):
        try:
            counters = psutil.net_io_counters()
            self._last_net_bytes_recv = counters.bytes_recv
            self._last_net_bytes_sent = counters.bytes_sent
            self._last_net_time = time.time()
        except Exception:
            # Fallback to sysfs if psutil net io is restricted
            rx, tx = self._read_sysfs_net_bytes()
            self._last_net_bytes_recv = rx
            self._last_net_bytes_sent = tx
            self._last_net_time = time.time()

    def _read_sysfs_net_bytes(self) -> (int, int):
        total_rx = 0
        total_tx = 0
        for iface in glob.glob('/sys/class/net/*'):
            rx_f = os.path.join(iface, 'statistics', 'rx_bytes')
            tx_f = os.path.join(iface, 'statistics', 'tx_bytes')
            try:
                if os.path.exists(rx_f):
                    with open(rx_f, 'r') as f:
                        total_rx += int(f.read().strip())
                if os.path.exists(tx_f):
                    with open(tx_f, 'r') as f:
                        total_tx += int(f.read().strip())
            except Exception:
                pass
        return total_rx, total_tx

    def get_cpu_info(self) -> Dict[str, Any]:
        """Returns overall CPU usage, per-core usage, and frequency."""
        overall_pct = psutil.cpu_percent(interval=None)
        per_core = psutil.cpu_percent(interval=None, percpu=True)
        freq = None
        try:
            f = psutil.cpu_freq()
            if f:
                freq = round(f.current, 1)
        except Exception:
            pass

        return {
            "overall_percent": overall_pct,
            "per_core_percent": per_core,
            "core_count": psutil.cpu_count(logical=True),
            "physical_core_count": psutil.cpu_count(logical=False),
            "freq_mhz": freq
        }

    def get_memory_info(self) -> Dict[str, Any]:
        """Returns virtual memory and swap memory usage."""
        vm = psutil.virtual_memory()
        swap = psutil.swap_memory()
        return {
            "ram": {
                "total": vm.total,
                "used": vm.used,
                "available": vm.available,
                "free": vm.free,
                "percent": vm.percent,
            },
            "swap": {
                "total": swap.total,
                "used": swap.used,
                "free": swap.free,
                "percent": swap.percent if swap.total > 0 else 0.0,
                "has_swap": swap.total > 0
            }
        }

    def get_disk_info(self) -> List[Dict[str, Any]]:
        """Returns disk usage for primary partitions."""
        disks = []
        seen_mounts = set()
        for p in psutil.disk_partitions(all=False):
            if p.mountpoint in seen_mounts or p.fstype in ('squashfs', 'tmpfs', 'devtmpfs'):
                continue
            try:
                u = psutil.disk_usage(p.mountpoint)
                seen_mounts.add(p.mountpoint)
                disks.append({
                    "device": p.device,
                    "mountpoint": p.mountpoint,
                    "fstype": p.fstype,
                    "total": u.total,
                    "used": u.used,
                    "free": u.free,
                    "percent": u.percent
                })
            except Exception:
                continue
        # Fallback if no normal partitions found
        if not disks:
            try:
                u = psutil.disk_usage('/')
                disks.append({
                    "device": "root",
                    "mountpoint": "/",
                    "fstype": "ext4",
                    "total": u.total,
                    "used": u.used,
                    "free": u.free,
                    "percent": u.percent
                })
            except Exception:
                pass
        return disks

    def get_cpu_temperature(self) -> Optional[float]:
        """Reads CPU package temperature from sensors or sysfs."""
        # 1. Try psutil sensors_temperatures
        try:
            temps = psutil.sensors_temperatures()
            if temps:
                for key in ('coretemp', 'x86_pkg_temp', 'cpu_thermal', 'k10temp'):
                    if key in temps and temps[key]:
                        return round(temps[key][0].current, 1)
                # Any first temperature reading
                for entry_list in temps.values():
                    if entry_list:
                        return round(entry_list[0].current, 1)
        except Exception:
            pass

        # 2. Try sysfs thermal zones
        try:
            for tz in sorted(glob.glob('/sys/class/thermal/thermal_zone*')):
                type_path = os.path.join(tz, 'type')
                temp_path = os.path.join(tz, 'temp')
                if os.path.exists(type_path) and os.path.exists(temp_path):
                    with open(type_path) as tf:
                        ztype = tf.read().strip().lower()
                    if 'pkg' in ztype or 'cpu' in ztype or 'x86' in ztype or 'acpi' in ztype:
                        with open(temp_path) as valf:
                            val = float(valf.read().strip())
                            return round(val / 1000.0, 1) if val > 1000 else round(val, 1)
        except Exception:
            pass

        return None

    def get_network_speed(self) -> Dict[str, float]:
        """Calculates download and upload speed in KB/s."""
        now = time.time()
        time_delta = now - self._last_net_time
        if time_delta <= 0:
            time_delta = 1.0

        try:
            counters = psutil.net_io_counters()
            current_rx = counters.bytes_recv
            current_tx = counters.bytes_sent
        except Exception:
            current_rx, current_tx = self._read_sysfs_net_bytes()

        down_speed_kb = max(0.0, (current_rx - self._last_net_bytes_recv) / (1024.0 * time_delta))
        up_speed_kb = max(0.0, (current_tx - self._last_net_bytes_sent) / (1024.0 * time_delta))

        self._last_net_bytes_recv = current_rx
        self._last_net_bytes_sent = current_tx
        self._last_net_time = now

        return {
            "download_kbps": round(down_speed_kb, 1),
            "upload_kbps": round(up_speed_kb, 1)
        }

    def get_uptime_string(self) -> str:
        """Returns human-formatted uptime string."""
        try:
            with open('/proc/uptime', 'r') as f:
                uptime_seconds = float(f.readline().split()[0])
            days = int(uptime_seconds // 86400)
            hours = int((uptime_seconds % 86400) // 3600)
            minutes = int((uptime_seconds % 3600) // 60)
            if days > 0:
                return f"{days}d {hours}h {minutes}m"
            return f"{hours}h {minutes}m"
        except Exception:
            return "Unavailable"

    def get_top_processes(self, limit: int = 15, sort_by: str = "cpu") -> List[Dict[str, Any]]:
        """Returns top running processes sorted by cpu or memory."""
        procs = []
        for p in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent', 'status']):
            try:
                info = p.info
                procs.append({
                    "pid": info['pid'],
                    "name": info['name'] or "unknown",
                    "user": info['username'] or "user",
                    "cpu_percent": round(info['cpu_percent'] or 0.0, 1),
                    "memory_percent": round(info['memory_percent'] or 0.0, 1),
                    "status": info['status'] or "running"
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        key = "cpu_percent" if sort_by == "cpu" else "memory_percent"
        procs.sort(key=lambda x: x[key], reverse=True)
        return procs[:limit]

    def terminate_process(self, pid: int) -> (bool, str):
        """Safely sends SIGTERM to a user-owned process."""
        try:
            p = psutil.Process(pid)
            # Prevent killing system critical init
            if pid <= 1:
                return False, "Cannot terminate init/system process."
            p.terminate()
            return True, f"Process {p.name()} (PID {pid}) termination requested."
        except psutil.NoSuchProcess:
            return False, f"Process {pid} does not exist."
        except psutil.AccessDenied:
            return False, f"Access denied. Process {pid} requires root privileges."
        except Exception as e:
            return False, f"Error: {str(e)}"
