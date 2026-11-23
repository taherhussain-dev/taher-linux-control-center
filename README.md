# Taher Linux Control Center

> A modern, responsive, and lightweight Personal Linux Utilities Suite tailored for **Zorin OS 18.1** on the **Dell Latitude 7310**.

Built with **Python 3.12**, **GTK 4**, **Libadwaita 1.5**, and **SQLite3**, adhering to native GNOME and macOS System Settings design principles.

---

## 🖥️ Target System Profile

Inspected and calibrated specifically for your hardware:
* **Device Model:** Dell Latitude 7310 (Notebook)
* **Operating System:** Zorin OS 18.1 (based on Ubuntu 24.04 LTS "noble")
* **Display Server:** Wayland native
* **Linux Kernel:** `7.0.0-43-generic` (x86_64)
* **Processor (CPU):** Intel(R) Core(TM) i5-10310U @ 1.70 GHz (4 Cores / 8 Threads, up to 4.4 GHz)
* **Memory (RAM):** 8 GB LPDDR4 (7.4 GiB usable, lightweight footprint < 45 MB RAM)
* **Storage:** 256 GB NVMe SSD (`nvme0n1`)
* **Battery:** `DELL HRGYV99` (BYD Li-ion, 6370 mAh design capacity)
* **Network:** Intel Wi-Fi 6 (`wlo1`) + Loopback

---

## 🚀 The Eight Integrated Utilities

### 1. 📊 System Monitor
* **Real-time CPU Usage:** Overall percentage, per-core utilization meters, and live core clock speeds.
* **Memory & Swap:** Real-time RAM utilization, available memory, and swap status with automatic low-memory warnings.
* **Storage Gauges:** Live capacity metrics across primary disk partitions.
* **Hardware Thermals:** Intel package temperature telemetry (`x86_pkg_temp` / `hwmon9`).
* **Active Process Explorer:** Instant table of top CPU and memory consumer processes with PID, user, and safe termination capabilities.
* **System Uptime & Live Network Speed:** Polling every 2 seconds without UI freeze.

### 2. 🔋 Battery Health Manager
* **Live Telemetry:** Charge percentage, AC / Discharging state, live wattage drain (`~1.5W - 8W`), and real-time operating voltage.
* **Capacity Degradation Audit:** Compares current full capacity against original factory design capacity (currently **100% health** on your unit).
* **Dell Latitude Longevity Guide:** Curated hardware care recommendations (20% - 80% charge threshold advice, thermal airflow precautions, and Dell BIOS Power Management profile guidance).
* **Firmware Safety:** Strictly read-only; never alters BIOS or charging thresholds without authorization.

### 3. 💾 Storage Analyzer
* **Disk Allocation Overview:** High-level visual consumption breakdown of root and home directories.
* **Category Breakdown:** Discovers space taken by Downloads, Documents, Pictures, Videos, Music, Caches, and Trash.
* **Largest Files Inspector:** Scans and lists large files (> 5 MB) for easy review.
* **Safe Cleanup Center:** Identifies disposable thumbnail caches and trash contents. 
* *Safety Guarantee:* Requires explicit item selection and confirmation before performing any cleanup. Never deletes personal documents automatically.

### 4. 🛠️ System Maintenance Center
* **Automated Health Checks:** Checks for active swap, healthy root disk headroom, clean systemd units, and package manager integrity.
* **Pending Update Scanner:** Safely queries available APT package upgrades and Flatpak updates without running root commands.
* **Routine Maintenance Runner:** Previews commands (`sudo apt clean`, `journalctl --vacuum-time=7d`, `flatpak uninstall --unused`) with dry-run confirmations.

### 5. 📦 Backup Assistant
* **Archive Creator:** Packages user directories into compressed `.tar.gz` or `.zip` archives.
* **Cryptographic Integrity:** Computes and verifies SHA-256 hashes for every backup created.
* **Catalog & History:** Maintains a local SQLite registry (`backups.db`) of all past archives.
* **Interactive Restore:** Safely inspects archive contents and restores files with non-destructive overwrite guards.

### 6. 📋 Clipboard Manager
* **Transparent Privacy:** Monitoring is disabled by default to prevent silent capture of sensitive passwords or tokens.
* **Searchable History:** Instant text filter across copied snippets.
* **One-Click Re-copy:** Restores any historical snippet directly back to your active system clipboard.
* **Management Controls:** Delete individual snippets or purge the entire local SQLite database.

### 7. 🚀 Application Launcher
* **Desktop Entry Scanner:** Automatically parses and indexes `.desktop` files from `/usr/share/applications`, `~/.local/share/applications`, and Flatpak exports.
* **Instant Search & Categorization:** Filter applications by category (Development, System, Internet, Office, Utilities) or search query.
* **Favorites System:** Pin frequently used tools to the top of your launcher.
* **Detached Execution:** Safely spawns applications in independent processes.

### 8. 🌐 Network Monitor
* **Active Interface Inspector:** Details IP addresses, MAC address, MTU, and link state for `wlo1` and virtual interfaces.
* **Live Bandwidth Speeds:** Dynamic download and upload throughput calculation in KB/s.
* **Session Traffic Counters:** Tracks total megabytes downloaded and uploaded during the current application session.
* **Read-only Safety:** Non-intrusive monitoring without changing network adapters or DNS settings.

---

## 📂 Project Structure

```
taher-linux-control-center/
├── control_center/
│   ├── config.py                 # Application paths, constants & DB locations
│   ├── services/                 # Independent Backend Engines
│   │   ├── system_monitor.py     # CPU, RAM, swap, disk, thermals, processes
│   │   ├── battery_health.py     # Sysfs power supply & Dell care logic
│   │   ├── storage_analyzer.py   # Disk breakdown & safe cleanup
│   │   ├── maintenance.py        # Health diagnostics & update checks
│   │   ├── backup_manager.py     # Tar/zip creation, SHA-256, SQLite registry
│   │   ├── clipboard_service.py  # SQLite clipboard store & privacy toggle
│   │   ├── app_launcher.py       # Desktop app indexer & launcher
│   │   └── network_monitor.py    # Interfaces, speeds & session data
│   ├── ui/                       # Modern Libadwaita / GTK4 Interface
│   │   ├── window.py             # Split-view window with macOS-style sidebar
│   │   ├── style.css             # Rounded cards, subtle badges & typography
│   │   └── views/                # 8 Dedicated View Modules + About View
├── tests/
│   └── test_services.py          # Automated test suite (100% pass)
├── assets/
│   └── icon.svg                  # Custom vector application icon
├── taher-control-center.desktop   # Zorin OS application launcher file
├── install.sh                    # One-command desktop installer
├── run.sh                        # Command-line launcher shortcut
├── main.py                       # Unified entry point (GUI + CLI + Test runner)
└── README.md                     # Documentation
```

---

## ⚡ Quick Start & Installation

### Option 1: Install into Zorin OS Menu (Recommended)
Run the automated installer script:
```bash
cd /home/taher/.gemini/antigravity/scratch/taher-linux-control-center
./install.sh
```
*This installs the vector icon and `.desktop` launcher so **Taher Linux Control Center** appears directly in your Zorin OS Start Menu and Application Grid.*

### Option 2: Run Directly via Graphical Interface
From your terminal on your desktop session:
```bash
python3 /home/taher/.gemini/antigravity/scratch/taher-linux-control-center/main.py
```
*(Or use `./run.sh`)*

### Option 3: Fast Terminal Dashboard (CLI Mode)
If you are working inside a terminal without a graphical window:
```bash
python3 /home/taher/.gemini/antigravity/scratch/taher-linux-control-center/main.py --cli
```

### Option 4: Run Built-in Automated Tests
```bash
python3 /home/taher/.gemini/antigravity/scratch/taher-linux-control-center/main.py --test
```

---

## 🔒 Security & Safety Principles

1. **No Root Privilege Escalation by Default:** The application runs entirely as a standard unprivileged user.
2. **No Automatic File Deletions:** Any cache cleanup or file restoration requires explicit user confirmation.
3. **Firmware & Partition Safety:** Never modifies GRUB, EFI, swap partitions, or BIOS settings automatically.
4. **Privacy-Conscious Clipboard:** Clipboard tracking is disabled by default; you have full control over when to activate or purge it.
5. **Local Data Persistence:** All SQLite databases and configuration files are kept strictly within your user profile (`~/.local/share/taher-control-center`).
