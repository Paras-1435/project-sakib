from __future__ import annotations

from models.database import db
from utils.helpers import today_text, time_text


def add_attendance(student_id: int, name: str, roll_no: str) -> tuple[bool, dict]:
    date = today_text()
    current_time = time_text()
    with db() as conn:
        existing = conn.execute(
            "SELECT * FROM attendance WHERE roll_no = ? AND date = ?",
            (roll_no, date),
        ).fetchone()
        if existing:
            return False, dict(existing)
        conn.execute(
            """
            INSERT INTO attendance (student_id, name, roll_no, date, time, status)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (student_id, name, roll_no, date, current_time, "Present"),
        )
    return True, {"student_id": student_id, "name": name, "roll_no": roll_no, "date": date, "time": current_time, "status": "Present"}


def records(name: str = "", roll_no: str = "", date: str = "") -> list[dict]:
    clauses: list[str] = []
    params: list[str] = []
    if name.strip():
        clauses.append("name LIKE ?")
        params.append(f"%{name.strip()}%")
    if roll_no.strip():
        clauses.append("roll_no LIKE ?")
        params.append(f"%{roll_no.strip()}%")
    if date.strip():
        clauses.append("date = ?")
        params.append(date.strip())
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    with db() as conn:
        rows = conn.execute(
            f"SELECT id, student_id, name, roll_no, date, time, status FROM attendance {where} ORDER BY date DESC, time DESC",
            params,
        ).fetchall()
    return [dict(row) for row in rows]


def delete_record(record_id: int) -> None:
    with db() as conn:
        conn.execute("DELETE FROM attendance WHERE id = ?", (record_id,))


def today_count() -> int:
    with db() as conn:
        return int(conn.execute("SELECT COUNT(*) AS count FROM attendance WHERE date = ?", (today_text(),)).fetchone()["count"])


def recent(limit: int = 8) -> list[dict]:
    with db() as conn:
        rows = conn.execute(
            "SELECT id, name, roll_no, date, time, status FROM attendance ORDER BY date DESC, time DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]


def attendance_percentage() -> float:
    with db() as conn:
        student_count = int(conn.execute("SELECT COUNT(*) AS count FROM students").fetchone()["count"])
        present_today = int(conn.execute("SELECT COUNT(*) AS count FROM attendance WHERE date = ?", (today_text(),)).fetchone()["count"])
    return 0.0 if student_count == 0 else round((present_today / student_count) * 100, 2)
