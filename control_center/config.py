"""Application configuration, constants, and path resolvers."""

import os
from pathlib import Path

APP_ID = "com.taher.linux.control_center"
APP_NAME = "Taher Linux Control Center"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "Modern Personal Linux Utilities Suite tailored for Zorin OS"

# User paths
USER_HOME = Path.home()
CONFIG_DIR = USER_HOME / ".config" / "taher-control-center"
DATA_DIR = USER_HOME / ".local" / "share" / "taher-control-center"
CACHE_DIR = USER_HOME / ".cache" / "taher-control-center"
BACKUP_DIR_DEFAULT = USER_HOME / "Backups"

# Databases & local state files
CLIPBOARD_DB_PATH = DATA_DIR / "clipboard.db"
BACKUP_DB_PATH = DATA_DIR / "backups.db"
FAVORITES_FILE = CONFIG_DIR / "favorite_apps.json"
SETTINGS_FILE = CONFIG_DIR / "settings.json"

def ensure_dirs():
    """Ensure required application directories exist."""
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        BACKUP_DIR_DEFAULT.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        # Fallback to /tmp if home directories are restricted (e.g. sandbox testing)
        pass
