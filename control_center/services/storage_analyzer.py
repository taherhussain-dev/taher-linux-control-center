"""Storage Analyzer Service: Space breakdown, category analysis, cache auditing & safe cleanup."""

import os
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional

class StorageAnalyzerService:
    def __init__(self, target_dir: Optional[Path] = None):
        self.target_dir = target_dir or Path.home()

    def get_filesystem_overview(self) -> Dict[str, Any]:
        """Returns total, used, free and percentage for the primary root and home filesystems."""
        try:
            stat = shutil.disk_usage(self.target_dir)
            total = stat.total
            used = stat.used
            free = stat.free
            percent = round((used / total) * 100.0, 1) if total > 0 else 0.0
            return {
                "path": str(self.target_dir),
                "total_bytes": total,
                "used_bytes": used,
                "free_bytes": free,
                "percent": percent
            }
        except Exception:
            return {
                "path": str(self.target_dir),
                "total_bytes": 0,
                "used_bytes": 0,
                "free_bytes": 0,
                "percent": 0.0
            }

    def analyze_home_categories(self) -> Dict[str, Any]:
        """Scans standard XDG directories to estimate space used by categories."""
        categories = {
            "Downloads": self.target_dir / "Downloads",
            "Documents": self.target_dir / "Documents",
            "Pictures": self.target_dir / "Pictures",
            "Videos": self.target_dir / "Videos",
            "Music": self.target_dir / "Music",
            "Desktop": self.target_dir / "Desktop",
            "User Cache": self.target_dir / ".cache",
            "Trash": self.target_dir / ".local" / "share" / "Trash"
        }

        results = {}
        for cat_name, cat_path in categories.items():
            size = 0
            count = 0
            if cat_path.exists():
                try:
                    for root, _, files in os.walk(cat_path):
                        for f in files:
                            fp = os.path.join(root, f)
                            try:
                                if not os.path.islink(fp):
                                    size += os.path.getsize(fp)
                                    count += 1
                            except (OSError, FileNotFoundError):
                                continue
                except Exception:
                    pass
            results[cat_name] = {
                "path": str(cat_path),
                "size_bytes": size,
                "file_count": count
            }

        return results

    def find_largest_items(self, search_dir: Optional[Path] = None, limit: int = 15) -> List[Dict[str, Any]]:
        """Finds the largest individual files inside the search directory."""
        scan_dir = search_dir or self.target_dir
        items = []

        try:
            for root, dirs, files in os.walk(scan_dir):
                # Skip deep hidden virtual dirs or mounts
                dirs[:] = [d for d in dirs if not d.startswith('.git') and not d.startswith('.cache')]
                for f in files:
                    fp = os.path.join(root, f)
                    try:
                        if not os.path.islink(fp):
                            sz = os.path.getsize(fp)
                            if sz > 5 * 1024 * 1024:  # Only track files > 5 MB
                                items.append({
                                    "name": f,
                                    "path": fp,
                                    "size_bytes": sz,
                                    "is_dir": False
                                })
                    except (OSError, FileNotFoundError):
                        continue
        except Exception:
            pass

        items.sort(key=lambda x: x["size_bytes"], reverse=True)
        return items[:limit]

    def scan_cleanup_candidates(self) -> List[Dict[str, Any]]:
        """Scans for safe, non-destructive cleanup candidates (caches, thumbnails, trash)."""
        candidates = []

        # 1. User thumbnails cache
        thumb_dir = self.target_dir / ".cache" / "thumbnails"
        if thumb_dir.exists():
            sz, count = self._get_dir_size_and_count(thumb_dir)
            if sz > 0:
                candidates.append({
                    "id": "thumbnails",
                    "title": "Thumbnail Image Cache",
                    "description": "Cached preview images of files and photos. Safe to clear; will regenerate when viewed.",
                    "path": str(thumb_dir),
                    "size_bytes": sz,
                    "item_count": count,
                    "safe": True
                })

        # 2. User Trash
        trash_dir = self.target_dir / ".local" / "share" / "Trash"
        if trash_dir.exists():
            sz, count = self._get_dir_size_and_count(trash_dir)
            if sz > 0:
                candidates.append({
                    "id": "trash",
                    "title": "User Trash Bin",
                    "description": "Files deleted by user waiting in trash bin.",
                    "path": str(trash_dir),
                    "size_bytes": sz,
                    "item_count": count,
                    "safe": True
                })

        # 3. Old browser / general app caches
        generic_cache = self.target_dir / ".cache"
        if generic_cache.exists():
            sz, count = self._get_dir_size_and_count(generic_cache)
            if sz > 0:
                candidates.append({
                    "id": "app_cache",
                    "title": "User Application Caches",
                    "description": "Temporary cached downloads and web/app assets in ~/.cache.",
                    "path": str(generic_cache),
                    "size_bytes": sz,
                    "item_count": count,
                    "safe": False  # requires careful selection
                })

        return candidates

    def _get_dir_size_and_count(self, dir_path: Path) -> (int, int):
        total_size = 0
        count = 0
        try:
            for root, _, files in os.walk(dir_path):
                for f in files:
                    fp = os.path.join(root, f)
                    try:
                        if not os.path.islink(fp):
                            total_size += os.path.getsize(fp)
                            count += 1
                    except (OSError, FileNotFoundError):
                        continue
        except Exception:
            pass
        return total_size, count

    def execute_safe_cleanup(self, candidate_ids: List[str]) -> (int, List[str]):
        """Executes safe deletion for confirmed safe candidate types only."""
        freed_bytes = 0
        logs = []

        if "thumbnails" in candidate_ids:
            thumb_dir = self.target_dir / ".cache" / "thumbnails"
            if thumb_dir.exists():
                try:
                    sz, _ = self._get_dir_size_and_count(thumb_dir)
                    shutil.rmtree(thumb_dir, ignore_errors=True)
                    thumb_dir.mkdir(parents=True, exist_ok=True)
                    freed_bytes += sz
                    logs.append(f"Cleared thumbnail cache ({round(sz / (1024*1024), 2)} MB freed).")
                except Exception as e:
                    logs.append(f"Failed to clear thumbnails: {e}")

        if "trash" in candidate_ids:
            trash_files = self.target_dir / ".local" / "share" / "Trash" / "files"
            trash_info = self.target_dir / ".local" / "share" / "Trash" / "info"
            try:
                sz = 0
                if trash_files.exists():
                    s, _ = self._get_dir_size_and_count(trash_files)
                    sz += s
                    shutil.rmtree(trash_files, ignore_errors=True)
                    trash_files.mkdir(parents=True, exist_ok=True)
                if trash_info.exists():
                    shutil.rmtree(trash_info, ignore_errors=True)
                    trash_info.mkdir(parents=True, exist_ok=True)
                freed_bytes += sz
                logs.append(f"Emptied user trash bin ({round(sz / (1024*1024), 2)} MB freed).")
            except Exception as e:
                logs.append(f"Failed to empty trash: {e}")

        return freed_bytes, logs
