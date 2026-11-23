#!/usr/bin/env bash
# ==============================================================================
# Installer for Taher Linux Control Center on Zorin OS
# ==============================================================================

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DESKTOP_DIR="$HOME/.local/share/applications"
APP_ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"

echo "======================================================================"
echo "  Installing Taher Linux Control Center into Zorin OS..."
echo "======================================================================"

# 1. Ensure local directories exist
mkdir -p "$APP_DESKTOP_DIR"
mkdir -p "$APP_ICON_DIR"

# 2. Make main script executable
chmod +x "$PROJECT_DIR/main.py"

# 3. Install application icon
cp "$PROJECT_DIR/assets/icon.svg" "$APP_ICON_DIR/com.taher.linux.control_center.svg"
echo "✓ Installed application icon to $APP_ICON_DIR"

# 4. Generate & install customized .desktop file
cat <<EOF > "$APP_DESKTOP_DIR/taher-control-center.desktop"
[Desktop Entry]
Version=1.0
Type=Application
Name=Taher Linux Control Center
GenericName=System Utilities Suite
Comment=Modern Personal Linux Utilities Suite tailored for Zorin OS
Exec=/usr/bin/python3 "$PROJECT_DIR/main.py"
Icon=com.taher.linux.control_center
Terminal=false
Categories=System;Utility;Settings;Monitor;
StartupNotify=true
StartupWMClass=com.taher.linux.control_center
Keywords=System;Monitor;Battery;Storage;Maintenance;Backup;Clipboard;Launcher;Network;
EOF

chmod +x "$APP_DESKTOP_DIR/taher-control-center.desktop"
echo "✓ Installed desktop launcher to $APP_DESKTOP_DIR/taher-control-center.desktop"

# 5. Update desktop database if available
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APP_DESKTOP_DIR" 2>/dev/null || true
fi

echo "======================================================================"
echo "  Installation Complete!"
echo "  You can now launch 'Taher Linux Control Center':"
echo "    1. From your Zorin OS Start Menu / Application Grid"
echo "    2. Or directly from terminal: python3 $PROJECT_DIR/main.py"
echo "    3. Or in terminal CLI mode:  python3 $PROJECT_DIR/main.py --cli"
echo "======================================================================"
