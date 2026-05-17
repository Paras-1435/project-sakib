# Web-Based Face Recognition Attendance System

A complete Flask web application for school or college attendance using browser webcam capture, OpenCV, SQLite, CSV, and Excel export.

## Features

- Admin login with default credentials
- Modern responsive dashboard
- Browser webcam student image capture
- Face detection during capture
- Lightweight OpenCV LBPH face model training
- Real-time webcam attendance from the browser
- Multi-face recognition
- One attendance entry per student per day
- Attendance saved to SQLite and daily CSV files
- Searchable attendance records
- Export attendance to CSV or Excel
- Manage, edit, and delete students
- Automatic model retraining after student changes
- Dark/light mode
- Toast notifications and sound notification

## Default Login

```text
Username: admin
Password: admin123
```

## Project Structure

```text
FaceRecognitionAttendance/
├── static/
│   ├── css/
│   ├── js/
│   └── images/
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   ├── add_student.html
│   ├── attendance.html
│   ├── view_attendance.html
│   └── manage_students.html
├── dataset/
├── trainer/
├── attendance/
├── database/
│   └── attendance.db
├── routes/
├── models/
├── services/
├── utils/
├── app.py
├── requirements.txt
├── README.md
└── haarcascade_frontalface_default.xml
```

## Installation

Use Python 3.11 or newer on Windows.

```powershell
cd D:\project-sakib\FaceRecognitionAttendance
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Important Windows Note

This project uses `opencv-contrib-python` for face recognition on Windows, so it does not require `dlib` or Visual Studio C++ Build Tools. The optional `face_recognition` package can still be added later, but it is not required for this app to work.

## How to Run

```powershell
cd D:\project-sakib\FaceRecognitionAttendance
.\.venv\Scripts\activate
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## Workflow

1. Login as admin.
2. Open **Add Student**.
3. Fill student details.
4. Start camera and capture 30 face images.
5. Save the student. The model trains automatically.
6. Open **Take Attendance** and start the browser webcam.
7. View, search, delete, and export records from **View Attendance**.
8. Edit or delete students from **Manage Students**.

## Data Storage

- Face images: `dataset/StudentName_RollNo/`
- Trained model metadata: `trainer/encodings.pkl`
- OpenCV LBPH model: `trainer/lbph_model.yml`
- Training cache: `trainer/training_cache.pkl`
- SQLite database: `database/attendance.db`
- Daily CSV files: `attendance/Attendance_YYYY-MM-DD.csv`

## Screenshots

Add screenshots for:

- Login page
- Dashboard
- Add Student page
- Take Attendance page
- View Attendance page
- Manage Students page

## Troubleshooting

### Browser camera does not open

- Use Chrome, Edge, or Firefox.
- Allow camera permissions.
- Close other apps using the webcam.
- Use `http://127.0.0.1:5000`, not a random file path.

### Training is slow

Training is optimized to use up to 8 images per student and cache unchanged encodings. The first training run is always slower than later runs.

### `cv2.face` is missing

Install the OpenCV contrib package inside the virtual environment:

```powershell
.\.venv\Scripts\activate
pip install opencv-contrib-python
```

### Recognition is inaccurate

- Capture clear images with good lighting.
- Keep one face visible during student registration.
- Re-train from **Manage Students**.
- Delete bad student images and capture again.

## Notes

This project is designed for local offline Windows use. Keep backups of `database/`, `dataset/`, `trainer/`, and `attendance/`.
