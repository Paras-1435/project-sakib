from __future__ import annotations

from models.database import db
from utils.helpers import now_text


def all_students(search: str = "") -> list[dict]:
    pattern = f"%{search.strip()}%"
    with db() as conn:
        rows = conn.execute(
            """
            SELECT id, name, roll_no, class AS class_name, section, email, phone, image_path, created_at
            FROM students
            WHERE ? = '%%'
               OR name LIKE ?
               OR roll_no LIKE ?
               OR class LIKE ?
               OR section LIKE ?
               OR email LIKE ?
            ORDER BY name COLLATE NOCASE
            """,
            (pattern, pattern, pattern, pattern, pattern, pattern),
        ).fetchall()
    return [dict(row) for row in rows]


def get_student(student_id: int) -> dict | None:
    with db() as conn:
        row = conn.execute(
            """
            SELECT id, name, roll_no, class AS class_name, section, email, phone, image_path, created_at
            FROM students WHERE id = ?
            """,
            (student_id,),
        ).fetchone()
    return dict(row) if row else None


def get_student_by_roll(roll_no: str) -> dict | None:
    with db() as conn:
        row = conn.execute(
            """
            SELECT id, name, roll_no, class AS class_name, section, email, phone, image_path, created_at
            FROM students WHERE roll_no = ?
            """,
            (roll_no.strip(),),
        ).fetchone()
    return dict(row) if row else None


def roll_exists(roll_no: str, exclude_id: int | None = None) -> bool:
    sql = "SELECT id FROM students WHERE roll_no = ?"
    params: tuple = (roll_no.strip(),)
    if exclude_id is not None:
        sql += " AND id != ?"
        params = (roll_no.strip(), exclude_id)
    with db() as conn:
        return conn.execute(sql, params).fetchone() is not None


def create_student(data: dict) -> int:
    with db() as conn:
        cursor = conn.execute(
            """
            INSERT INTO students (name, roll_no, class, section, email, phone, image_path, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["name"].strip(),
                data["roll_no"].strip(),
                data["class_name"].strip(),
                data["section"].strip(),
                data.get("email", "").strip(),
                data.get("phone", "").strip(),
                data["image_path"],
                now_text(),
            ),
        )
        return int(cursor.lastrowid)


def update_student(student_id: int, data: dict) -> None:
    with db() as conn:
        conn.execute(
            """
            UPDATE students
            SET name = ?, roll_no = ?, class = ?, section = ?, email = ?, phone = ?, image_path = ?
            WHERE id = ?
            """,
            (
                data["name"].strip(),
                data["roll_no"].strip(),
                data["class_name"].strip(),
                data["section"].strip(),
                data.get("email", "").strip(),
                data.get("phone", "").strip(),
                data["image_path"],
                student_id,
            ),
        )


def delete_student(student_id: int) -> dict | None:
    student = get_student(student_id)
    with db() as conn:
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    return student


def total_students() -> int:
    with db() as conn:
        return int(conn.execute("SELECT COUNT(*) AS count FROM students").fetchone()["count"])
