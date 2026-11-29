<div align="center">
  <img src="assets/icon.svg" width="100" height="100" alt="Taher Linux Control Center Logo" />
  <h1>Taher Linux Control Center</h1>
  <p><b>A native, local-first control center and 8-utility suite for Linux workstations.</b></p>
  
  <p>
    <a href="https://taherhussain-dev.github.io/taher-linux-control-center/" target="_blank"><b>Live Web Demo (Open Preview)</b></a> •
    <a href="#quick-install"><b>Quick Install</b></a> •
    <a href="#included-tools"><b>Utilities</b></a> •
    <a href="#database-architecture"><b>Database</b></a>
  </p>
</div>

---

### Interactive Web Preview (Test Before Installing)

You can try the UI and simulate all 8 utilities directly in your browser (using randomized demo data):

🔗 **Preview Link (Click to open in new tab):**  
<a href="https://taherhussain-dev.github.io/taher-linux-control-center/" target="_blank"><b>https://taherhussain-dev.github.io/taher-linux-control-center/</b></a>

---

### Quick Install

Run this command in your terminal:

```bash
curl -fsSL https://raw.githubusercontent.com/taherhussain-dev/taher-linux-control-center/main/install.sh | bash
```

Or clone and run manually:
```bash
git clone https://github.com/taherhussain-dev/taher-linux-control-center.git
cd taher-linux-control-center
./install.sh
```

To launch immediately after installation:
```bash
taher-control-center
```
(or open **Taher Linux Control Center** from your desktop app menu).

---

### Included Utilities

| Tool | Description |
| :--- | :--- |
| **System Monitor** | Live CPU usage, RAM/Swap counters, CPU temperature, uptime, and top processes. |
| **Battery Health** | Charge levels, wear rating, voltage, wattage draw, and cycle counts. |
| **Storage Analyzer** | Partition usage, category breakdown, large files finder, and safe cache cleaner. |
| **Maintenance Center** | APT/Flatpak update scanner, package cache cleaner, and journalctl log vacuum. |
| **Backup Assistant** | Compressed `.tar.gz` backup manager with SHA-256 integrity validation. |
| **Clipboard Manager** | Background clipboard tracker with searchable local SQLite storage. |
| **Application Launcher** | Instant search index for installed `.desktop` and Flatpak apps. |
| **Network Monitor** | Live download/upload throughput, session counters, and interface details. |

---

### Database Architecture
Uses **zero-configuration local SQLite** stored in `~/.local/share/taher-control-center/`:
1. `clipboard.db`: Stores snippet text, copy timestamps, deduplication hash, and pinning flags.
2. `backups.db`: Catalogs created `.tar.gz` archives, byte size, source paths, timestamp, and SHA-256 hashes.

---

### Project Structure
```
taher-linux-control-center/
├── assets/                  # Official SVG icon
├── control_center/          # Core GTK4 / Libadwaita desktop app & services
├── docs/                    # Technical documentation & Word specs (.docx)
├── web/                     # Live web preview (HTML, CSS, JS)
├── install.sh               # One-line terminal installer
├── main.py                  # Desktop & CLI entry point
├── vercel.json              # Vercel deployment configuration
└── README.md
```

### License
GPL-3.0 License.
