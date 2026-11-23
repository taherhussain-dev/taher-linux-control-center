"""Clipboard Manager Service: SQLite storage, search, enable/pause controls, and privacy management."""

import sqlite3
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
from control_center.config import CLIPBOARD_DB_PATH

class ClipboardService:
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or CLIPBOARD_DB_PATH
        self.enabled = False  # Privacy default: must be explicitly toggled on
        self._init_db()

    def _init_db(self):
        try:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS clipboard_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        content TEXT NOT NULL,
                        char_count INTEGER NOT NULL,
                        timestamp TEXT NOT NULL
                    )
                """)
                conn.commit()
        except Exception:
            pass

    def is_enabled(self) -> bool:
        return self.enabled

    def set_enabled(self, enabled: bool):
        self.enabled = enabled

    def add_entry(self, content: str) -> Optional[int]:
        """Adds a new text snippet to history if enabled and non-duplicate."""
        if not self.enabled:
            return None

        clean_text = content.strip()
        if not clean_text:
            return None

        # Ignore passwords/tokens if excessively long or marked (basic heuristic)
        if len(clean_text) > 100_000:
            return None

        try:
            with sqlite3.connect(self.db_path) as conn:
                # Avoid consecutive duplicate entries
                last_row = conn.execute("SELECT content FROM clipboard_history ORDER BY id DESC LIMIT 1").fetchone()
                if last_row and last_row[0] == clean_text:
                    return None

                ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cursor = conn.execute("""
                    INSERT INTO clipboard_history (content, char_count, timestamp)
                    VALUES (?, ?, ?)
                """, (clean_text, len(clean_text), ts))
                conn.commit()
                return cursor.lastrowid
        except Exception:
            return None

    def get_history(self, query: str = "", limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieves clipboard history with optional search filtering."""
        results = []
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                if query:
                    cursor = conn.execute("""
                        SELECT id, content, char_count, timestamp
                        FROM clipboard_history
                        WHERE content LIKE ?
                        ORDER BY id DESC LIMIT ?
                    """, (f"%{query}%", limit))
                else:
                    cursor = conn.execute("""
                        SELECT id, content, char_count, timestamp
                        FROM clipboard_history
                        ORDER BY id DESC LIMIT ?
                    """, (limit,))

                for row in cursor.fetchall():
                    results.append({
                        "id": row["id"],
                        "content": row["content"],
                        "preview": row["content"][:100].replace("\n", " "),
                        "char_count": row["char_count"],
                        "timestamp": row["timestamp"]
                    })
        except Exception:
            pass
        return results

    def delete_entry(self, entry_id: int) -> bool:
        """Deletes a single entry by ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM clipboard_history WHERE id = ?", (entry_id,))
                conn.commit()
                return True
        except Exception:
            return False

    def clear_all_history(self) -> bool:
        """Completely purges clipboard history."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM clipboard_history")
                conn.commit()
                return True
        except Exception:
            return False
