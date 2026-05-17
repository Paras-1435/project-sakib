from __future__ import annotations

from functools import wraps

from flask import Blueprint, jsonify, request, send_file, session

from models.attendance_model import attendance_percentage, delete_record, recent, records, today_count
from models.student_model import (
    all_students,
    create_student,
    delete_student,
    get_student,
    roll_exists,
    total_students,
    update_student,
)
from services.attendance_service import export_records
from services.face_service import (
    capture_student_image,
    delete_student_images,
    folder_for_student,
    image_files,
    recognize_frame,
    rename_student_folder,
    train_model,
)


api_bp = Blueprint("api", __name__)


def api_login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "admin" not in session:
            return jsonify({"success": False, "message": "Login required."}), 401
        return view(*args, **kwargs)

    return wrapped


def ok(**payload):
    return jsonify({"success": True, **payload})


def fail(message: str, status: int = 400):
    return jsonify({"success": False, "message": message}), status


@api_bp.route("/dashboard")
@api_login_required
def dashboard_summary():
    return ok(
        total_students=total_students(),
        today_attendance=today_count(),
        attendance_percentage=attendance_percentage(),
        recent_logs=recent(8),
    )


@api_bp.route("/students", methods=["GET"])
@api_login_required
def students_list():
    return ok(students=all_students(request.args.get("search", "")))


@api_bp.route("/students/check-roll/<roll_no>")
@api_login_required
def check_roll(roll_no: str):
    return ok(exists=roll_exists(roll_no))


@api_bp.route("/students/capture", methods=["POST"])
@api_login_required
def capture_student():
    try:
        result = capture_student_image(request.get_json(force=True))
        return ok(**result)
    except Exception as exc:
        return fail(str(exc))


@api_bp.route("/students", methods=["POST"])
@api_login_required
def students_create():
    data = request.get_json(force=True)
    required = ["name", "roll_no", "class_name", "section"]
    if any(not data.get(field, "").strip() for field in required):
        return fail("Name, roll number, class, and section are required.")
    if roll_exists(data["roll_no"]):
        return fail("Roll number already exists.")

    folder = folder_for_student(data["name"], data["roll_no"])
    captured = len(image_files(folder))
    if captured < 1:
        return fail("Capture student face images before saving.")

    data["image_path"] = folder.name
    try:
        student_id = create_student(data)
        training = train_model()
        return ok(
            message="Student saved and model trained successfully.",
            student_id=student_id,
            training=training,
        )
    except Exception as exc:
        return fail(str(exc))


@api_bp.route("/students/<int:student_id>", methods=["PUT"])
@api_login_required
def students_update(student_id: int):
    student = get_student(student_id)
    if not student:
        return fail("Student not found.", 404)
    data = request.get_json(force=True)
    required = ["name", "roll_no", "class_name", "section"]
    if any(not data.get(field, "").strip() for field in required):
        return fail("Name, roll number, class, and section are required.")
    if roll_exists(data["roll_no"], exclude_id=student_id):
        return fail("Another student already uses this roll number.")

    data["image_path"] = rename_student_folder(student["image_path"], data["name"], data["roll_no"])
    try:
        update_student(student_id, data)
        training = train_model()
        return ok(message="Student updated and model retrained.", training=training)
    except Exception as exc:
        return fail(str(exc))


@api_bp.route("/students/<int:student_id>", methods=["DELETE"])
@api_login_required
def students_delete(student_id: int):
    student = delete_student(student_id)
    if not student:
        return fail("Student not found.", 404)
    delete_student_images(student["image_path"])
    try:
        train_model()
    except Exception:
        pass
    return ok(message="Student deleted.")


@api_bp.route("/students/<int:student_id>/images")
@api_login_required
def student_images(student_id: int):
    student = get_student(student_id)
    if not student:
        return fail("Student not found.", 404)
    images = [path.name for path in image_files(folder_for_student(student["name"], student["roll_no"]))]
    return ok(images=images)


@api_bp.route("/train", methods=["POST"])
@api_login_required
def train():
    try:
        payload = train_model()
        return ok(message="Training complete.", training=payload)
    except Exception as exc:
        return fail(str(exc))


@api_bp.route("/recognize", methods=["POST"])
@api_login_required
def recognize():
    try:
        image = request.get_json(force=True).get("image", "")
        if not image:
            return fail("Camera frame is required.")
        result = recognize_frame(image)
        return ok(**result)
    except Exception as exc:
        return fail(str(exc))


@api_bp.route("/attendance")
@api_login_required
def attendance_records():
    return ok(
        records=records(
            request.args.get("name", ""),
            request.args.get("roll_no", ""),
            request.args.get("date", ""),
        )
    )


@api_bp.route("/attendance/<int:record_id>", methods=["DELETE"])
@api_login_required
def attendance_delete(record_id: int):
    delete_record(record_id)
    return ok(message="Attendance record deleted.")


@api_bp.route("/attendance/export/<format_name>")
@api_login_required
def attendance_export(format_name: str):
    if format_name not in {"csv", "excel"}:
        return fail("Unsupported export format.")
    path = export_records(
        format_name,
        {
            "name": request.args.get("name", ""),
            "roll_no": request.args.get("roll_no", ""),
            "date": request.args.get("date", ""),
        },
    )
    return send_file(path, as_attachment=True)
