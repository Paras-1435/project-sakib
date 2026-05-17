from __future__ import annotations

import pickle
import shutil
from pathlib import Path

import cv2
import numpy as np

from models.student_model import all_students, get_student_by_roll
from services.attendance_service import mark_present
from utils.helpers import decode_data_url_image, image_files, student_folder_name
from utils.paths import DATASET_DIR, ENCODINGS_PATH, HAAR_PATH, TRAINER_DIR, TRAINING_CACHE_PATH


MAX_CAPTURE_IMAGES = 30
MAX_TRAIN_IMAGES_PER_STUDENT = 8
MAX_TRAIN_IMAGE_SIZE = 260
RECOGNITION_TOLERANCE = 0.55
LBPH_MODEL_PATH = TRAINER_DIR / "lbph_model.yml"
LBPH_LABELS_PATH = TRAINER_DIR / "lbph_labels.pkl"
LBPH_FACE_SIZE = (180, 180)
LBPH_CONFIDENCE_THRESHOLD = 78.0


def _optional_face_recognition():
    try:
        import face_recognition
    except ModuleNotFoundError:
        return None
    return face_recognition


def _haar() -> cv2.CascadeClassifier:
    classifier = cv2.CascadeClassifier(str(HAAR_PATH))
    if classifier.empty():
        raise RuntimeError("OpenCV Haar cascade could not be loaded.")
    return classifier


def folder_for_student(name: str, roll_no: str) -> Path:
    return DATASET_DIR / student_folder_name(name, roll_no)


def capture_student_image(payload: dict) -> dict:
    name = payload.get("name", "").strip()
    roll_no = payload.get("roll_no", "").strip()
    image_data = payload.get("image", "")
    if not name or not roll_no or not image_data:
        raise ValueError("Name, roll number, and webcam image are required.")

    frame = decode_data_url_image(image_data)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = _haar().detectMultiScale(gray, scaleFactor=1.15, minNeighbors=5, minSize=(80, 80))
    if len(faces) == 0:
        return {"saved": False, "message": "No face detected. Keep your face centered.", "box": None}

    x, y, w, h = max(faces, key=lambda item: item[2] * item[3])
    folder = folder_for_student(name, roll_no)
    folder.mkdir(parents=True, exist_ok=True)
    current_count = len(image_files(folder))
    if current_count >= MAX_CAPTURE_IMAGES:
        return {"saved": False, "message": "30 images already captured.", "count": current_count, "box": _box(x, y, w, h)}

    face = frame[y : y + h, x : x + w]
    face = cv2.resize(face, (180, 180), interpolation=cv2.INTER_AREA)
    next_index = current_count + 1
    cv2.imwrite(str(folder / f"{roll_no}_{next_index:03d}.jpg"), face)
    return {"saved": True, "message": f"Captured {next_index}/30", "count": next_index, "box": _box(x, y, w, h)}


def _box(x: int, y: int, w: int, h: int) -> dict:
    return {"left": int(x), "top": int(y), "width": int(w), "height": int(h)}


def rename_student_folder(old_path_text: str, name: str, roll_no: str) -> str:
    new_path = folder_for_student(name, roll_no)
    old_path = DATASET_DIR / old_path_text if old_path_text else new_path
    if old_path.exists() and old_path != new_path:
        if new_path.exists():
            for file_path in image_files(old_path):
                target = new_path / file_path.name
                if target.exists():
                    target = new_path / f"{file_path.stem}_moved{file_path.suffix}"
                shutil.move(str(file_path), str(target))
            shutil.rmtree(old_path, ignore_errors=True)
        else:
            old_path.rename(new_path)
    return new_path.name


def delete_student_images(image_path: str) -> None:
    if image_path:
        shutil.rmtree(DATASET_DIR / image_path, ignore_errors=True)


def _load_cache() -> dict:
    if not TRAINING_CACHE_PATH.exists():
        return {}
    try:
        with TRAINING_CACHE_PATH.open("rb") as handle:
            return pickle.load(handle)
    except Exception:
        return {}


def _save_cache(cache: dict) -> None:
    with TRAINING_CACHE_PATH.open("wb") as handle:
        pickle.dump(cache, handle)


def _select_samples(paths: list[Path]) -> list[Path]:
    paths = sorted(paths)
    if len(paths) <= MAX_TRAIN_IMAGES_PER_STUDENT:
        return paths
    last = len(paths) - 1
    indexes = {round(i * last / (MAX_TRAIN_IMAGES_PER_STUDENT - 1)) for i in range(MAX_TRAIN_IMAGES_PER_STUDENT)}
    return [paths[index] for index in sorted(indexes)]


def _resize_for_training(image: np.ndarray) -> np.ndarray:
    height, width = image.shape[:2]
    largest = max(height, width)
    if largest <= MAX_TRAIN_IMAGE_SIZE:
        return image
    scale = MAX_TRAIN_IMAGE_SIZE / largest
    return cv2.resize(image, (int(width * scale), int(height * scale)), interpolation=cv2.INTER_AREA)


def _encode_image(face_recognition, path: Path, cache: dict) -> np.ndarray | None:
    stat = path.stat()
    key = str(path.resolve())
    cached = cache.get(key)
    if cached and cached.get("mtime") == stat.st_mtime and cached.get("size") == stat.st_size:
        return cached.get("encoding")

    image = face_recognition.load_image_file(str(path))
    image = _resize_for_training(image)
    height, width = image.shape[:2]
    encodings = face_recognition.face_encodings(image, [(0, width, height, 0)], num_jitters=1)
    if not encodings:
        return None
    cache[key] = {"mtime": stat.st_mtime, "size": stat.st_size, "encoding": encodings[0]}
    return encodings[0]


def train_model() -> dict:
    face_recognition = _optional_face_recognition()
    if face_recognition is None:
        return train_model_lbph()
    return train_model_face_recognition(face_recognition)


def train_model_lbph() -> dict:
    if not hasattr(cv2, "face"):
        raise RuntimeError(
            "OpenCV face recognizer is not available. Run: "
            ".venv\\Scripts\\python.exe -m pip install opencv-contrib-python"
        )

    students = all_students()
    images: list[np.ndarray] = []
    labels: list[int] = []
    label_map: dict[int, dict] = {}
    image_count = 0

    for label, student in enumerate(students):
        samples = _select_samples(image_files(DATASET_DIR / student["image_path"]))
        if not samples:
            continue
        label_map[label] = student
        for image_path in samples:
            image = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
            if image is None:
                continue
            image = cv2.resize(image, LBPH_FACE_SIZE, interpolation=cv2.INTER_AREA)
            image = cv2.equalizeHist(image)
            images.append(image)
            labels.append(label)
            image_count += 1

    if not images:
        raise RuntimeError("No face images were available for training.")

    recognizer = cv2.face.LBPHFaceRecognizer_create(radius=1, neighbors=8, grid_x=8, grid_y=8)
    recognizer.train(images, np.array(labels, dtype=np.int32))
    recognizer.write(str(LBPH_MODEL_PATH))

    payload = {
        "backend": "opencv_lbph",
        "labels": label_map,
        "trained_students": len(label_map),
        "trained_images": image_count,
        "mode": "lightweight",
    }
    with LBPH_LABELS_PATH.open("wb") as handle:
        pickle.dump(payload, handle)
    with ENCODINGS_PATH.open("wb") as handle:
        pickle.dump(payload, handle)
    return payload


def train_model_face_recognition(face_recognition) -> dict:
    students = all_students()
    cache = _load_cache()
    encodings: list[np.ndarray] = []
    metadata: list[dict] = []
    image_count = 0

    for student in students:
        samples = _select_samples(image_files(DATASET_DIR / student["image_path"]))
        student_encodings = []
        for image_path in samples:
            encoding = _encode_image(face_recognition, image_path, cache)
            if encoding is not None:
                student_encodings.append(encoding)
        if student_encodings:
            image_count += len(student_encodings)
            encodings.append(np.mean(student_encodings, axis=0))
            metadata.append(student)

    if not encodings:
        raise RuntimeError("No face images were available for training.")

    payload = {
        "encodings": encodings,
        "metadata": metadata,
        "trained_students": len(metadata),
        "trained_images": image_count,
        "mode": "lightweight",
    }
    with ENCODINGS_PATH.open("wb") as handle:
        pickle.dump(payload, handle)
    _save_cache(cache)
    return payload


def _load_model() -> dict:
    if not ENCODINGS_PATH.exists():
        raise RuntimeError("No trained model found. Add students and train first.")
    with ENCODINGS_PATH.open("rb") as handle:
        return pickle.load(handle)


def recognize_frame(image_data: str) -> dict:
    model = _load_model()
    if model.get("backend") == "opencv_lbph":
        return recognize_frame_lbph(image_data, model)

    face_recognition = _optional_face_recognition()
    if face_recognition is None:
        raise RuntimeError("This model was trained with face_recognition. Re-train once to use the OpenCV backend.")

    return recognize_frame_face_recognition(image_data, model, face_recognition)


def recognize_frame_lbph(image_data: str, model: dict) -> dict:
    if not LBPH_MODEL_PATH.exists():
        raise RuntimeError("OpenCV model file is missing. Re-train the model.")

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(str(LBPH_MODEL_PATH))
    label_map = model.get("labels", {})
    frame = decode_data_url_image(image_data)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    detections = _haar().detectMultiScale(gray, scaleFactor=1.15, minNeighbors=5, minSize=(80, 80))

    faces = []
    marked = []
    for x, y, w, h in detections:
        face = gray[y : y + h, x : x + w]
        face = cv2.resize(face, LBPH_FACE_SIZE, interpolation=cv2.INTER_AREA)
        face = cv2.equalizeHist(face)
        label, confidence = recognizer.predict(face)
        student = label_map.get(label) or label_map.get(str(label))
        result = {
            "name": "Unknown Person",
            "roll_no": "",
            "status": "Unknown",
            "color": "red",
            "box": _box(x, y, w, h),
            "message": "Unknown Person",
            "confidence": round(float(confidence), 2),
        }
        if student and confidence <= LBPH_CONFIDENCE_THRESHOLD:
            latest_student = get_student_by_roll(student["roll_no"]) or student
            created, record, message = mark_present(latest_student)
            result.update(
                {
                    "name": latest_student["name"],
                    "roll_no": latest_student["roll_no"],
                    "status": "Present",
                    "color": "green",
                    "time": record["time"],
                    "message": message,
                }
            )
            if created:
                marked.append(record)
        faces.append(result)

    return {"faces": faces, "marked": marked}


def recognize_frame_face_recognition(image_data: str, model: dict, face_recognition) -> dict:
    frame = decode_data_url_image(image_data)
    small = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
    rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_small, model="hog")
    face_encodings = face_recognition.face_encodings(rgb_small, face_locations)

    faces = []
    marked = []
    known_encodings = model.get("encodings", [])
    metadata = model.get("metadata", [])

    for location, encoding in zip(face_locations, face_encodings):
        top, right, bottom, left = [int(value * 4) for value in location]
        result = {
            "name": "Unknown Person",
            "roll_no": "",
            "status": "Unknown",
            "color": "red",
            "box": {"left": left, "top": top, "width": right - left, "height": bottom - top},
            "message": "Unknown Person",
        }
        if known_encodings:
            distances = face_recognition.face_distance(known_encodings, encoding)
            best_index = int(np.argmin(distances))
            if distances[best_index] < RECOGNITION_TOLERANCE:
                person = metadata[best_index]
                student = get_student_by_roll(person["roll_no"]) or person
                created, record, message = mark_present(student)
                result.update(
                    {
                        "name": student["name"],
                        "roll_no": student["roll_no"],
                        "status": "Present",
                        "color": "green",
                        "time": record["time"],
                        "message": message,
                    }
                )
                if created:
                    marked.append(record)
        faces.append(result)

    return {"faces": faces, "marked": marked}
