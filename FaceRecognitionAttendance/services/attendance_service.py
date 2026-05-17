from __future__ import annotations

import csv
from pathlib import Path

import pandas as pd

from models.attendance_model import add_attendance, records
from utils.helpers import today_text
from utils.paths import ATTENDANCE_DIR


def attendance_csv_path(date: str | None = None) -> Path:
    return ATTENDANCE_DIR / f"Attendance_{date or today_text()}.csv"


def mark_present(student: dict) -> tuple[bool, dict, str]:
    created, record = add_attendance(student["id"], student["name"], student["roll_no"])
    if created:
        path = attendance_csv_path(record["date"])
        write_header = not path.exists()
        with path.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            if write_header:
                writer.writerow(["Name", "RollNo", "Date", "Time", "Status"])
            writer.writerow([record["name"], record["roll_no"], record["date"], record["time"], record["status"]])
        return True, record, f"Marked present: {student['name']}"
    return False, record, f"{student['name']} already marked today"


def export_records(format_name: str, filters: dict) -> Path:
    data = records(filters.get("name", ""), filters.get("roll_no", ""), filters.get("date", ""))
    df = pd.DataFrame(data)
    if not df.empty:
        df = df[["name", "roll_no", "date", "time", "status"]]
        df.columns = ["Name", "RollNo", "Date", "Time", "Status"]
    suffix = "xlsx" if format_name == "excel" else "csv"
    path = ATTENDANCE_DIR / f"attendance_export_{today_text()}.{suffix}"
    if suffix == "xlsx":
        df.to_excel(path, index=False)
    else:
        df.to_csv(path, index=False)
    return path
