<div align="center">
  <img src="assets/icon.svg" width="100" height="100" alt="Apex Control Center Logo" />
  <h1>Apex Linux Control Center</h1>
  <p><b>A modern, local-first control hub and utility suite for Linux workstations.</b></p>
  
  <p>
    <a href="https://taherhussain-dev.github.io/taher-linux-control-center/web/" target="_blank"><b>Live Web Demo (Open Preview)</b></a> •
    <a href="#quick-install"><b>Quick Install</b></a> •
    <a href="#included-tools"><b>Utilities</b></a> •
    <a href="#database-architecture"><b>Database</b></a>
  </p>
</div>

---

### Interactive Web Preview (Test Before Installing)

You can try the complete UI and simulate utilities directly in your browser:

🔗 **Preview Link (Click to open in new tab):**  
<a href="https://taherhussain-dev.github.io/taher-linux-control-center/web/" target="_blank"><b>https://taherhussain-dev.github.io/taher-linux-control-center/web/</b></a>

> **Tip:** You can also copy and paste the link into any browser tab or mobile device.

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

To launch Apex immediately after installation:
```bash
apex-center
```
(or open **Apex Control Center** from your desktop app menu).

---

### Included Utilities

| Tool | Description |
| :--- | :--- |
| **System Monitor** | Live CPU usage, per-core metrics, RAM and swap counters. |
| **System Cleaner** | Purges orphaned packages, systemd journal logs, and thumbnail caches safely. |
| **Storage Analyzer** | Directory breakdown and mount point usage analyzer. |
| **Clipboard History** | Background clipboard tracker with searchable local database storage. |
| **Backup Vault** | Compressed `.tar.gz` backup manager with SHA-256 integrity validation. |
| **Network Sockets** | Active interfaces, TX/RX throughput metrics, and IP details. |
| **Battery Health** | Charge levels, cycle counts, health state, and power profile switcher. |
| **App Launcher** | Quick index for `.desktop` entries. |

---

### Database Architecture
Apex does not require any external database server like MySQL or PostgreSQL. It uses **zero-configuration local SQLite**:
1. `~/.local/share/apex-control-center/clipboard.db`:
   - Stores snippet text, copy timestamps, content hash, and pinning flags.
2. `~/.local/share/apex-control-center/backups.db`:
   - Catalogs created backup archives, file size, target paths, timestamp, and SHA-256 integrity hashes.

---

### Project Structure
```
taher-linux-control-center/
├── assets/                  # Icons & visual brand assets
│   └── icon.svg             # Official Apex Control Center logo
├── control_center/          # Core desktop application (GTK / Libadwaita)
│   ├── services/            # Service modules (sqlite, cleaner, monitor, etc.)
│   └── ui/                  # Desktop views & styles
├── docs/                    # Technical documentation & Word specs
├── web/                     # Web preview frontend (HTML, CSS, JS)
│   ├── index.html
│   ├── style.css
│   └── app.js
├── install.sh               # One-line terminal installer
├── main.py                  # Desktop application entry point
├── vercel.json              # Vercel deployment configuration
└── README.md
```

### License
GPL-3.0 License.
