"""SQLite persistence for Ubalde Smart Tools."""

import os
import sqlite3
from contextlib import closing
from typing import Iterable, Optional


class AppDatabase:
    """Store theme preferences and translation history."""

    def __init__(self, db_path: Optional[str] = None):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = db_path or os.path.join(base_dir, "ubalde_tools.db")
        self.create_tables()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_tables(self) -> None:
        with closing(self._connect()) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS translation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_language TEXT NOT NULL,
                    target_language TEXT NOT NULL,
                    source_text TEXT NOT NULL,
                    translated_text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.commit()

    def get_theme(self) -> str:
        with closing(self._connect()) as connection:
            row = connection.execute(
                "SELECT value FROM settings WHERE key = ?",
                ("theme",),
            ).fetchone()
        return row[0] if row and row[0] in ("dark", "light") else "dark"

    def set_theme(self, theme: str) -> None:
        if theme not in ("dark", "light"):
            raise ValueError("Theme must be 'dark' or 'light'")
        with closing(self._connect()) as connection:
            connection.execute(
                "INSERT INTO settings(key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                ("theme", theme),
            )
            connection.commit()

    def add_translation(
        self,
        source_language: str,
        target_language: str,
        source_text: str,
        translated_text: str,
    ) -> None:
        with closing(self._connect()) as connection:
            connection.execute(
                """
                INSERT INTO translation_history
                    (source_language, target_language, source_text, translated_text)
                VALUES (?, ?, ?, ?)
                """,
                (
                    source_language,
                    target_language,
                    source_text.strip(),
                    translated_text.strip(),
                ),
            )
            connection.commit()

    def get_translation_history(self, limit: int = 20) -> Iterable[tuple]:
        with closing(self._connect()) as connection:
            return connection.execute(
                """
                SELECT source_language, target_language, source_text,
                       translated_text, created_at
                FROM translation_history
                ORDER BY id DESC
                LIMIT ?
                """,
                (max(1, limit),),
            ).fetchall()
