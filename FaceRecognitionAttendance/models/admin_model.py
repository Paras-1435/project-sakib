from __future__ import annotations

from models.database import db
from utils.security import verify_password


def authenticate_admin(username: str, password: str) -> bool:
    with db() as conn:
        row = conn.execute("SELECT password FROM admin WHERE username = ?", (username.strip(),)).fetchone()
    return bool(row and verify_password(password, row["password"]))
