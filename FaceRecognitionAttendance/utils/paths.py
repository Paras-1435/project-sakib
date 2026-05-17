from __future__ import annotations

import shutil
from pathlib import Path

import cv2


BASE_DIR = Path(__file__).resolve().parents[1]
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"
DATASET_DIR = BASE_DIR / "dataset"
TRAINER_DIR = BASE_DIR / "trainer"
ATTENDANCE_DIR = BASE_DIR / "attendance"
DATABASE_DIR = BASE_DIR / "database"
DB_PATH = DATABASE_DIR / "attendance.db"
ENCODINGS_PATH = TRAINER_DIR / "encodings.pkl"
TRAINING_CACHE_PATH = TRAINER_DIR / "training_cache.pkl"
HAAR_PATH = BASE_DIR / "haarcascade_frontalface_default.xml"


def ensure_project_folders() -> None:
    for folder in (
        STATIC_DIR / "css",
        STATIC_DIR / "js",
        STATIC_DIR / "images",
        TEMPLATES_DIR,
        DATASET_DIR,
        TRAINER_DIR,
        ATTENDANCE_DIR,
        DATABASE_DIR,
    ):
        folder.mkdir(parents=True, exist_ok=True)
    ensure_haar_cascade()


def ensure_haar_cascade() -> Path:
    source = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
    if (not HAAR_PATH.exists() or HAAR_PATH.stat().st_size < 1000) and source.exists():
        shutil.copyfile(source, HAAR_PATH)
    return HAAR_PATH
