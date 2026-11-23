"""Network Monitor Service: Connection status, interface details, live throughput & session stats."""

import os
import time
import glob
import psutil
from typing import Dict, List, Any

class NetworkMonitorService:
    def __init__(self):
        self.session_start_time = time.time()
        self.session_rx_start = 0
        self.session_tx_start = 0

        self._last_rx = 0
        self._last_tx = 0
        self._last_time = 0.0

        self._init_session()

    def _get_raw_counters(self) -> (int, int):
        try:
            c = psutil.net_io_counters()
            return c.bytes_recv, c.bytes_sent
        except Exception:
            pass

        # Fallback to sysfs
        total_rx = 0
        total_tx = 0
        for iface in glob.glob('/sys/class/net/*'):
            rx_f = os.path.join(iface, 'statistics', 'rx_bytes')
            tx_f = os.path.join(iface, 'statistics', 'tx_bytes')
            try:
                if os.path.exists(rx_f):
                    with open(rx_f) as f:
                        total_rx += int(f.read().strip())
                if os.path.exists(tx_f):
                    with open(tx_f) as f:
                        total_tx += int(f.read().strip())
            except Exception:
                pass
        return total_rx, total_tx

    def _init_session(self):
        rx, tx = self._get_raw_counters()
        self.session_rx_start = rx
        self.session_tx_start = tx
        self._last_rx = rx
        self._last_tx = tx
        self._last_time = time.time()

    def get_interfaces(self) -> List[Dict[str, Any]]:
        """Gathers hardware and IP address information for all local interfaces."""
        interfaces = []
        stats = psutil.net_if_stats()
        addrs = psutil.net_if_addrs()

        all_names = set(stats.keys()) | set(addrs.keys())

        # Also inspect sysfs directly to catch interfaces in containers or sandboxes
        for sys_iface in glob.glob('/sys/class/net/*'):
            all_names.add(os.path.basename(sys_iface))

        for name in sorted(all_names):
            iface_stats = stats.get(name)
            iface_addrs = addrs.get(name, [])

            # Infer type
            if name.startswith('wl') or 'wifi' in name or 'wlan' in name:
                conn_type = "Wi-Fi (Wireless)"
            elif name.startswith('en') or name.startswith('eth'):
                conn_type = "Ethernet (Wired)"
            elif name.startswith('lo'):
                conn_type = "Loopback"
            elif name.startswith('tun') or name.startswith('wg') or name.startswith('tap'):
                conn_type = "VPN Tunnel"
            else:
                conn_type = "Network Interface"

            # Check operstate
            is_up = False
            if iface_stats:
                is_up = iface_stats.isup
            else:
                state_file = f"/sys/class/net/{name}/operstate"
                if os.path.exists(state_file):
                    try:
                        with open(state_file) as sf:
                            is_up = (sf.read().strip().lower() == "up")
                    except Exception:
                        pass

            # IP addresses
            ipv4_list = [a.address for a in iface_addrs if a.family.name == 'AF_INET']
            mac_addr = next((a.address for a in iface_addrs if a.family.name in ('AF_LINK', 'AF_PACKET')), "")

            # If MAC missing, read sysfs
            if not mac_addr:
                addr_file = f"/sys/class/net/{name}/address"
                if os.path.exists(addr_file):
                    try:
                        with open(addr_file) as af:
                            mac_addr = af.read().strip()
                    except Exception:
                        pass

            interfaces.append({
                "name": name,
                "type": conn_type,
                "is_up": is_up,
                "ipv4": ipv4_list[0] if ipv4_list else "Not assigned",
                "mac": mac_addr or "N/A",
                "speed_mbps": iface_stats.speed if iface_stats else 0
            })

        return interfaces

    def get_realtime_metrics(self) -> Dict[str, Any]:
        """Calculates instantaneous download/upload rates and session total consumption."""
        now = time.time()
        time_delta = max(0.5, now - self._last_time)

        cur_rx, cur_tx = self._get_raw_counters()

        # Rates (KB/s)
        rx_speed_kb = max(0.0, (cur_rx - self._last_rx) / (1024.0 * time_delta))
        tx_speed_kb = max(0.0, (cur_tx - self._last_tx) / (1024.0 * time_delta))

        # Session totals (MB)
        session_rx_mb = max(0.0, (cur_rx - self.session_rx_start) / (1024.0 * 1024.0))
        session_tx_mb = max(0.0, (cur_tx - self.session_tx_start) / (1024.0 * 1024.0))

        self._last_rx = cur_rx
        self._last_tx = cur_tx
        self._last_time = now

        # Online status
        is_online = any(i["is_up"] and i["name"] != "lo" for i in self.get_interfaces())

        return {
            "is_online": is_online,
            "download_speed_kb": round(rx_speed_kb, 1),
            "upload_speed_kb": round(tx_speed_kb, 1),
            "session_download_mb": round(session_rx_mb, 2),
            "session_upload_mb": round(session_tx_mb, 2),
            "session_duration_seconds": int(now - self.session_start_time)
        }
