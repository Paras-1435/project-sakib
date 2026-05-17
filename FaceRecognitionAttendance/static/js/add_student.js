const video = document.getElementById("video");
const overlay = document.getElementById("overlay");
const captureCanvas = document.getElementById("captureCanvas");
const cameraSelect = document.getElementById("cameraSelect");
const captureCount = document.getElementById("captureCount");
const captureStatus = document.getElementById("captureStatus");
const trainingBox = document.getElementById("trainingBox");
let captured = 0;
let capturing = false;

function studentPayload() {
    return {
        name: document.getElementById("name").value.trim(),
        roll_no: document.getElementById("rollNo").value.trim(),
        class_name: document.getElementById("className").value.trim(),
        section: document.getElementById("section").value.trim(),
        email: document.getElementById("email").value.trim(),
        phone: document.getElementById("phone").value.trim(),
    };
}

function validateStudent() {
    const data = studentPayload();
    if (!data.name || !data.roll_no || !data.class_name || !data.section) {
        toast("Name, roll number, class, and section are required.", "error");
        return false;
    }
    return true;
}

document.getElementById("startCamera").addEventListener("click", async () => {
    try {
        await startVideo(video, cameraSelect.value);
        captureStatus.textContent = "Camera running. Keep one face centered.";
        toast("Camera started.", "success");
    } catch (error) {
        toast("Unable to open camera.", "error");
    }
});

document.getElementById("captureImages").addEventListener("click", async () => {
    if (!validateStudent() || !video.srcObject) {
        toast("Start camera and fill student details first.", "error");
        return;
    }
    const roll = document.getElementById("rollNo").value.trim();
    try {
        const check = await apiFetch(`/api/students/check-roll/${encodeURIComponent(roll)}`);
        if (check.exists) {
            toast("This roll number already exists.", "error");
            return;
        }
    } catch (error) {
        toast(error.message, "error");
        return;
    }

    capturing = true;
    while (capturing && captured < 30) {
        try {
            const image = captureFrame(video, captureCanvas);
            const data = await apiFetch("/api/students/capture", {
                method: "POST",
                body: JSON.stringify({ ...studentPayload(), image }),
            });
            captureStatus.textContent = data.message;
            if (data.box) {
                drawBoxes(video, overlay, [{ name: "Face detected", box: data.box, color: "green" }]);
            }
            if (data.saved) {
                captured = data.count;
                captureCount.textContent = captured;
            }
        } catch (error) {
            captureStatus.textContent = error.message;
        }
        await new Promise(resolve => setTimeout(resolve, 230));
    }
    capturing = false;
    if (captured >= 30) {
        toast("30 face images captured.", "success");
    }
});

document.getElementById("saveStudent").addEventListener("click", async () => {
    if (!validateStudent()) return;
    if (captured < 1) {
        toast("Capture face images before saving.", "error");
        return;
    }
    trainingBox.hidden = false;
    try {
        const data = await apiFetch("/api/students", {
            method: "POST",
            body: JSON.stringify(studentPayload()),
        });
        toast(`${data.message} Trained ${data.training.trained_students} students.`, "success");
        document.getElementById("studentForm").reset();
        captured = 0;
        captureCount.textContent = "0";
        drawBoxes(video, overlay, []);
    } catch (error) {
        toast(error.message, "error");
    } finally {
        trainingBox.hidden = true;
    }
});

document.getElementById("clearForm").addEventListener("click", () => {
    captured = 0;
    captureCount.textContent = "0";
    drawBoxes(video, overlay, []);
});

loadCameras(cameraSelect);
