from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from typing import Iterable

from utils.helpers import now_text
from utils.paths import DB_PATH, ensure_project_folders
from utils.security import hash_password


DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin123"


@contextmanager
def db() -> Iterable[sqlite3.Connection]:
    ensure_project_folders()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _column_names(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}


def _add_column_if_missing(conn: sqlite3.Connection, table: str, column: str, ddl: str) -> None:
    if column not in _column_names(conn, table):
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {ddl}")


def init_database() -> None:
    with db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS admin (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                roll_no TEXT UNIQUE NOT NULL,
                class TEXT NOT NULL DEFAULT '',
                section TEXT NOT NULL DEFAULT '',
                email TEXT NOT NULL DEFAULT '',
                phone TEXT NOT NULL DEFAULT '',
                image_path TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                name TEXT NOT NULL,
                roll_no TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                status TEXT NOT NULL,
                UNIQUE(roll_no, date)
            )
            """
        )

        _add_column_if_missing(conn, "students", "class", "class TEXT NOT NULL DEFAULT ''")
        _add_column_if_missing(conn, "students", "section", "section TEXT NOT NULL DEFAULT ''")
        _add_column_if_missing(conn, "students", "email", "email TEXT NOT NULL DEFAULT ''")
        _add_column_if_missing(conn, "students", "phone", "phone TEXT NOT NULL DEFAULT ''")
        _add_column_if_missing(conn, "students", "image_path", "image_path TEXT NOT NULL DEFAULT ''")
        _add_column_if_missing(conn, "students", "created_at", f"created_at TEXT NOT NULL DEFAULT '{now_text()}'")
        _add_column_if_missing(conn, "attendance", "student_id", "student_id INTEGER")

        row = conn.execute("SELECT id FROM admin WHERE username = ?", (DEFAULT_USERNAME,)).fetchone()
        if row is None:
            conn.execute(
                "INSERT INTO admin (username, password) VALUES (?, ?)",
                (DEFAULT_USERNAME, hash_password(DEFAULT_PASSWORD)),
            )
