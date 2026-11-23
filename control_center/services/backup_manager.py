"""Backup Assistant Service: Create archives, SHA-256 checksums, SQLite backup catalog, restore."""

import os
import tarfile
import zipfile
import hashlib
import sqlite3
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from control_center.config import BACKUP_DB_PATH, BACKUP_DIR_DEFAULT

class BackupManagerService:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or BACKUP_DB_PATH
        self._init_db()

    def _init_db(self):
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS backups (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        source_path TEXT NOT NULL,
                        backup_file TEXT NOT NULL UNIQUE,
                        format TEXT NOT NULL,
                        size_bytes INTEGER NOT NULL,
                        sha256 TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                """)
                conn.commit()
        except Exception:
            pass

    def calculate_sha256(self, file_path: str) -> str:
        """Calculates SHA-256 hash of a file."""
        hasher = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                hasher.update(chunk)
        return hasher.hexdigest()

    def create_backup(
        self,
        source_paths: List[str],
        destination_dir: str,
        backup_name: str,
        fmt: str = "tar.gz"
    ) -> Dict[str, Any]:
        """Creates a compressed archive of source folders and logs to database."""
        dest_dir = Path(destination_dir)
        dest_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = "".join(c for c in backup_name if c.isalnum() or c in ('-', '_')).strip() or "backup"
        filename = f"{safe_name}_{timestamp}.{fmt}"
        target_file = dest_dir / filename

        if target_file.exists():
            raise FileExistsError(f"Backup file {target_file} already exists.")

        # Create archive
        if fmt == "tar.gz":
            with tarfile.open(target_file, "w:gz") as tar:
                for sp in source_paths:
                    p = Path(sp)
                    if p.exists():
                        tar.add(p, arcname=p.name)
        elif fmt == "zip":
            with zipfile.ZipFile(target_file, "w", zipfile.ZIP_DEFLATED) as zipf:
                for sp in source_paths:
                    p = Path(sp)
                    if p.is_dir():
                        for root, _, files in os.walk(p):
                            for file in files:
                                fpath = Path(root) / file
                                zipf.write(fpath, arcname=fpath.relative_to(p.parent))
                    elif p.is_file():
                        zipf.write(p, arcname=p.name)
        else:
            raise ValueError(f"Unsupported format: {fmt}")

        size_bytes = target_file.stat().st_size
        sha256_hash = self.calculate_sha256(str(target_file))
        created_at = datetime.datetime.now().isoformat()

        # Save to database
        sources_str = ";".join(source_paths)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO backups (name, source_path, backup_file, format, size_bytes, sha256, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (backup_name, sources_str, str(target_file), fmt, size_bytes, sha256_hash, created_at))
            conn.commit()

        return {
            "name": backup_name,
            "backup_file": str(target_file),
            "size_bytes": size_bytes,
            "sha256": sha256_hash,
            "created_at": created_at
        }

    def list_backups(self) -> List[Dict[str, Any]]:
        """Returns all recorded backups."""
        backups = []
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("SELECT * FROM backups ORDER BY id DESC")
                for row in cursor.fetchall():
                    b_path = row["backup_file"]
                    exists = os.path.exists(b_path)
                    backups.append({
                        "id": row["id"],
                        "name": row["name"],
                        "source_path": row["source_path"],
                        "backup_file": b_path,
                        "format": row["format"],
                        "size_bytes": row["size_bytes"],
                        "sha256": row["sha256"],
                        "created_at": row["created_at"],
                        "exists_on_disk": exists
                    })
        except Exception:
            pass
        return backups

    def verify_integrity(self, backup_id: int) -> Dict[str, Any]:
        """Recomputes SHA-256 of backup file and compares against recorded hash."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM backups WHERE id = ?", (backup_id,)).fetchone()
            if not row:
                return {"valid": False, "message": "Backup record not found in database."}

            b_path = row["backup_file"]
            if not os.path.exists(b_path):
                return {"valid": False, "message": f"Backup file not found at {b_path}"}

            current_hash = self.calculate_sha256(b_path)
            matches = (current_hash == row["sha256"])
            return {
                "valid": matches,
                "recorded_sha256": row["sha256"],
                "computed_sha256": current_hash,
                "message": "Checksums match perfectly. Archive integrity verified!" if matches else "Checksum mismatch! Archive may be corrupted or modified."
            }

    def inspect_archive(self, backup_path: str) -> List[str]:
        """Lists files contained within the backup archive."""
        if not os.path.exists(backup_path):
            return []

        entries = []
        if backup_path.endswith('.tar.gz') or backup_path.endswith('.tar'):
            with tarfile.open(backup_path, "r:*") as tar:
                entries = [m.name for m in tar.getmembers()][:100]
        elif backup_path.endswith('.zip'):
            with zipfile.ZipFile(backup_path, "r") as z:
                entries = z.namelist()[:100]
        return entries

    def restore_backup(self, backup_path: str, restore_dest: str) -> Dict[str, Any]:
        """Restores files from an archive into the specified destination."""
        dest = Path(restore_dest)
        dest.mkdir(parents=True, exist_ok=True)

        if backup_path.endswith('.tar.gz') or backup_path.endswith('.tar'):
            with tarfile.open(backup_path, "r:*") as tar:
                # Safe extraction (prevent directory traversal)
                for member in tar.getmembers():
                    if member.name.startswith('/') or '..' in member.name:
                        continue
                    try:
                        tar.extract(member, path=dest, filter='data')
                    except TypeError:
                        tar.extract(member, path=dest)
        elif backup_path.endswith('.zip'):
            with zipfile.ZipFile(backup_path, "r") as z:
                for member in z.namelist():
                    if member.startswith('/') or '..' in member:
                        continue
                    z.extract(member, path=dest)

        return {
            "success": True,
            "destination": str(dest)
        }
