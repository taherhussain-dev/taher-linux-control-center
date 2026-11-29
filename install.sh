#!/usr/bin/env bash
# Apex Linux Control Center Installer
# Supports Debian/Ubuntu, Fedora, Arch Linux

set -e

REPO_URL="https://github.com/taherhussain221-sketch/taher-linux-control-center.git"
INSTALL_DIR="$HOME/.local/share/apex-control-center"
BIN_DIR="$HOME/.local/bin"

echo "=================================================="
echo "    Installing Apex Linux Control Center          "
echo "=================================================="

# Check and install git and python3 dependencies if apt is available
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

# Clone or update repository
echo "[2/4] Setting up installation files..."
mkdir -p "$BIN_DIR"
if [ -d "$INSTALL_DIR/.git" ]; then
    echo "Updating existing installation..."
    cd "$INSTALL_DIR" && git pull --quiet
else
    echo "Cloning Apex repository to $INSTALL_DIR..."
    rm -rf "$INSTALL_DIR"
    git clone --depth 1 "$REPO_URL" "$INSTALL_DIR"
fi

# Create launcher executable
echo "[3/4] Creating terminal launcher command..."
cat << 'EOF' > "$BIN_DIR/apex-center"
#!/usr/bin/env bash
APP_DIR="$HOME/.local/share/apex-control-center"
if [ -d "$APP_DIR" ]; then
    python3 "$APP_DIR/main.py" "$@"
else
    echo "Apex Control Center directory not found at $APP_DIR"
    exit 1
fi
EOF
chmod +x "$BIN_DIR/apex-center"

# Desktop shortcut installation
echo "[4/4] Registering desktop application shortcut..."
mkdir -p "$HOME/.local/share/applications"
mkdir -p "$HOME/.local/share/icons/hicolor/scalable/apps"
cp "$INSTALL_DIR/assets/icon.svg" "$HOME/.local/share/icons/hicolor/scalable/apps/apex-control-center.svg" 2>/dev/null || true

cat << EOF > "$HOME/.local/share/applications/apex-control-center.desktop"
[Desktop Entry]
Name=Apex Control Center
Comment=Native Linux System Utility Suite & Resource Monitor
Exec=$BIN_DIR/apex-center
Icon=apex-control-center
Terminal=false
Type=Application
Categories=System;Monitor;Utility;Settings;
Keywords=Linux;Monitor;Cleanup;Clipboard;Backup;
StartupNotify=true
EOF

# Ensure ~/.local/bin is in PATH instructions
echo ""
echo "=================================================="
echo " Apex Control Center installed successfully!       "
echo "=================================================="
echo "Run from terminal: apex-center"
echo "Or search for 'Apex Control Center' in your desktop launcher."
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo "Note: Add $HOME/.local/bin to your PATH if not already present:"
    echo '  echo '\''export PATH="$HOME/.local/bin:$PATH"'\'' >> ~/.bashrc && source ~/.bashrc'
fi
