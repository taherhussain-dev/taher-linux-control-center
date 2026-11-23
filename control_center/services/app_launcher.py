"""Application Launcher Service: Scan desktop apps, search, categories, favorites & safe launch."""

import os
import json
import shlex
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Set, Optional
from control_center.config import FAVORITES_FILE

STANDARD_APP_DIRS = [
    Path("/usr/share/applications"),
    Path("/usr/local/share/applications"),
    Path.home() / ".local" / "share" / "applications",
    Path("/var/lib/flatpak/exports/share/applications"),
    Path.home() / ".local" / "share" / "flatpak" / "exports" / "share" / "applications"
]

CATEGORY_MAPPINGS = {
    "Development": ["Development", "IDE", "Programming", "Debugger"],
    "System": ["System", "Settings", "PackageManager", "Monitor", "TerminalEmulator"],
    "Internet": ["Network", "WebBrowser", "Email", "Chat", "InstantMessaging"],
    "Office": ["Office", "WordProcessor", "Spreadsheet", "Presentation"],
    "Graphics": ["Graphics", "RasterGraphics", "VectorGraphics", "Viewer"],
    "Media": ["AudioVideo", "Audio", "Video", "Player", "Recorder"],
    "Utilities": ["Utility", "Archiving", "Compression", "FileTools"]
}

class AppLauncherService:
    def __init__(self, favorites_path: Optional[Path] = None):
        self.favorites_path = favorites_path or FAVORITES_FILE
        self._favorites: Set[str] = set()
        self._load_favorites()
        self._apps_cache: List[Dict[str, Any]] = []

    def _load_favorites(self):
        try:
            if self.favorites_path.exists():
                with open(self.favorites_path, "r") as f:
                    data = json.load(f)
                    self._favorites = set(data.get("favorites", []))
        except Exception:
            self._favorites = set()

    def _save_favorites(self):
        try:
            self.favorites_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.favorites_path, "w") as f:
                json.dump({"favorites": list(self._favorites)}, f, indent=2)
        except Exception:
            pass

    def toggle_favorite(self, app_id: str) -> bool:
        """Toggles an app's favorite status."""
        if app_id in self._favorites:
            self._favorites.remove(app_id)
            is_fav = False
        else:
            self._favorites.add(app_id)
            is_fav = True
        self._save_favorites()
        return is_fav

    def is_favorite(self, app_id: str) -> bool:
        return app_id in self._favorites

    def _parse_desktop_file(self, file_path: Path) -> Optional[Dict[str, Any]]:
        """Parses a Freedesktop .desktop entry file."""
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
        except Exception:
            return None

        in_desktop_entry = False
        data: Dict[str, str] = {}

        for line in lines:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line == "[Desktop Entry]":
                in_desktop_entry = True
                continue
            elif line.startswith("[") and line.endswith("]"):
                if in_desktop_entry:
                    # End of main Desktop Entry group
                    break
                continue

            if in_desktop_entry and "=" in line:
                key, _, value = line.partition("=")
                key = key.strip()
                val = value.strip()
                if key not in data:
                    data[key] = val

        # Filter out hidden or non-application entries
        if data.get("Type") != "Application":
            return None
        if data.get("NoDisplay", "false").lower() == "true":
            return None
        if data.get("Hidden", "false").lower() == "true":
            return None

        name = data.get("Name", file_path.stem)
        exec_cmd = data.get("Exec", "")
        if not exec_cmd:
            return None

        # Clean %u, %F, %f, %U exec codes
        clean_exec = " ".join([arg for arg in exec_cmd.split() if not arg.startswith("%")])

        categories_raw = data.get("Categories", "")
        cat_list = [c.strip() for c in categories_raw.split(";") if c.strip()]

        # Map to main UI category
        assigned_category = "Utilities"
        for main_cat, keywords in CATEGORY_MAPPINGS.items():
            if any(k in cat_list for k in keywords):
                assigned_category = main_cat
                break

        app_id = file_path.name
        return {
            "id": app_id,
            "name": name,
            "generic_name": data.get("GenericName", ""),
            "comment": data.get("Comment", ""),
            "icon": data.get("Icon", "application-x-executable"),
            "exec": clean_exec,
            "raw_exec": exec_cmd,
            "categories": cat_list,
            "main_category": assigned_category,
            "file_path": str(file_path),
            "is_favorite": app_id in self._favorites
        }

    def scan_applications(self, force_refresh: bool = False) -> List[Dict[str, Any]]:
        """Scans all standard system and user locations for .desktop entries."""
        if self._apps_cache and not force_refresh:
            # Update favorite state on cached items
            for app in self._apps_cache:
                app["is_favorite"] = app["id"] in self._favorites
            return self._apps_cache

        apps_by_id: Dict[str, Dict[str, Any]] = {}
        for app_dir in STANDARD_APP_DIRS:
            if app_dir.exists():
                try:
                    for entry in app_dir.glob("*.desktop"):
                        if entry.name not in apps_by_id:
                            parsed = self._parse_desktop_file(entry)
                            if parsed:
                                apps_by_id[entry.name] = parsed
                except Exception:
                    continue

        self._apps_cache = sorted(apps_by_id.values(), key=lambda a: a["name"].lower())
        return self._apps_cache

    def search_apps(self, query: str = "", category: str = "All") -> List[Dict[str, Any]]:
        """Filters scanned applications by search query and category."""
        apps = self.scan_applications()
        filtered = []
        q = query.strip().lower()

        for app in apps:
            # Category match
            if category != "All" and category != "Favorites":
                if app["main_category"] != category:
                    continue
            elif category == "Favorites":
                if not app["is_favorite"]:
                    continue

            # Query match
            if q:
                in_name = q in app["name"].lower()
                in_comment = q in app["comment"].lower()
                in_generic = q in app["generic_name"].lower()
                if not (in_name or in_comment or in_generic):
                    continue

            filtered.append(app)

        # Sort favorites first, then alphabetically
        filtered.sort(key=lambda x: (not x["is_favorite"], x["name"].lower()))
        return filtered

    def launch_app(self, app_id: str) -> (bool, str):
        """Safely launches an application using detached process."""
        app = next((a for a in self.scan_applications() if a["id"] == app_id), None)
        if not app:
            return False, f"Application {app_id} not found."

        cmd = app["exec"]
        try:
            args = shlex.split(cmd)
            subprocess.Popen(args, start_new_session=True)
            return True, f"Launched {app['name']}"
        except Exception as e:
            return False, f"Failed to launch {app['name']}: {str(e)}"
