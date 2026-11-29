#!/usr/bin/env bash
# Taher Linux Control Center Installer
# Supports Debian/Ubuntu, Fedora, Arch Linux

set -e

REPO_URL="https://github.com/taherhussain-dev/taher-linux-control-center.git"
INSTALL_DIR="$HOME/.local/share/taher-control-center-app"
BIN_DIR="$HOME/.local/bin"

echo "=================================================="
echo "    Installing Taher Linux Control Center         "
echo "=================================================="

if command -v apt-get >/dev/null 2>&1; then
    echo "[1/4] Ensuring runtime dependencies on Debian/Ubuntu..."
    sudo apt-get update -qq || true
    sudo apt-get install -y -qq python3 python3-gi python3-gi-cairo gir1.2-gtk-4.0 gir1.2-adw-1 git curl || true
elif command -v dnf >/dev/null 2>&1; then
    echo "[1/4] Ensuring runtime dependencies on Fedora..."
    sudo dnf install -y python3 python3-gobject gtk4 libadwaita git curl || true
elif command -v pacman >/dev/null 2>&1; then
    echo "[1/4] Ensuring runtime dependencies on Arch..."
    sudo pacman -Sy --noconfirm python python-gobject gtk4 libadwaita git curl || true
fi

echo "[2/4] Setting up installation files..."
mkdir -p "$BIN_DIR"
if [ -d "$INSTALL_DIR/.git" ]; then
    echo "Updating existing installation..."
    cd "$INSTALL_DIR" && git pull --quiet
else
    echo "Cloning repository to $INSTALL_DIR..."
    rm -rf "$INSTALL_DIR"
    git clone --depth 1 "$REPO_URL" "$INSTALL_DIR"
fi

echo "[3/4] Creating terminal launcher command..."
cat << 'EOF' > "$BIN_DIR/taher-control-center"
#!/usr/bin/env bash
APP_DIR="$HOME/.local/share/taher-control-center-app"
if [ -d "$APP_DIR" ]; then
    python3 "$APP_DIR/main.py" "$@"
else
    echo "Taher Linux Control Center directory not found at $APP_DIR"
    exit 1
fi
EOF
chmod +x "$BIN_DIR/taher-control-center"

echo "[4/4] Registering desktop application shortcut..."
mkdir -p "$HOME/.local/share/applications"
mkdir -p "$HOME/.local/share/icons/hicolor/scalable/apps"
cp "$INSTALL_DIR/assets/icon.svg" "$HOME/.local/share/icons/hicolor/scalable/apps/taher-control-center.svg" 2>/dev/null || true

cat << EOF > "$HOME/.local/share/applications/taher-control-center.desktop"
[Desktop Entry]
Name=Taher Linux Control Center
Comment=Personal Linux Utilities Suite & Resource Monitor
Exec=$BIN_DIR/taher-control-center
Icon=taher-control-center
Terminal=false
Type=Application
Categories=System;Monitor;Utility;Settings;
Keywords=Linux;Monitor;Cleanup;Clipboard;Backup;
StartupNotify=true
EOF

echo ""
echo "=================================================="
echo " Taher Linux Control Center installed!            "
echo "=================================================="
echo "Run from terminal: taher-control-center"
echo "Or search for 'Taher Linux Control Center' in your app menu."
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo "Note: Add $HOME/.local/bin to your PATH if not already present:"
    echo '  echo '\''export PATH="$HOME/.local/bin:$PATH"'\'' >> ~/.bashrc && source ~/.bashrc'
fi
