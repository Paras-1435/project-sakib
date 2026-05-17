from __future__ import annotations

import base64
import re
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np


def now_text() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today_text() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def time_text() -> str:
    return datetime.now().strftime("%H:%M:%S")


def sanitize_filename(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9_-]+", "_", value.strip())
    value = re.sub(r"_+", "_", value).strip("_")
    return value or "Student"


def student_folder_name(name: str, roll_no: str) -> str:
    return f"{sanitize_filename(name)}_{sanitize_filename(roll_no)}"


def decode_data_url_image(data_url: str) -> np.ndarray:
    if "," in data_url:
        data_url = data_url.split(",", 1)[1]
    image_bytes = base64.b64decode(data_url)
    array = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Invalid image data.")
    return image


def image_files(folder: Path) -> list[Path]:
    extensions = {".jpg", ".jpeg", ".png", ".bmp"}
    return [path for path in folder.rglob("*") if path.suffix.lower() in extensions]
