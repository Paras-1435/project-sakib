const video = document.getElementById("video");
const overlay = document.getElementById("overlay");
const captureCanvas = document.getElementById("captureCanvas");
const cameraSelect = document.getElementById("cameraSelect");
const statusText = document.getElementById("recognitionStatus");
const sessionLogs = document.getElementById("sessionLogs");
let attendanceRunning = false;
let recognitionTimer = null;

async function recognizeLoop() {
    if (!attendanceRunning || !video.srcObject) return;
    try {
        const image = captureFrame(video, captureCanvas);
        const data = await apiFetch("/api/recognize", {
            method: "POST",
            body: JSON.stringify({ image }),
        });
        drawBoxes(video, overlay, data.faces);
        if (data.faces.length) {
            statusText.textContent = data.faces.map(face => face.message).join(" | ");
        } else {
            statusText.textContent = "No face detected.";
        }
        data.marked.forEach(record => {
            beep();
            toast(`Attendance marked: ${record.name}`, "success");
            sessionLogs.insertAdjacentHTML("afterbegin", `
                <tr>
                    <td>${record.name}</td>
                    <td>${record.roll_no}</td>
                    <td>${record.time}</td>
                    <td>${record.status}</td>
                </tr>
            `);
        });
    } catch (error) {
        statusText.textContent = error.message;
    }
    recognitionTimer = setTimeout(recognizeLoop, 700);
}

document.getElementById("startAttendance").addEventListener("click", async () => {
    try {
        await startVideo(video, cameraSelect.value);
        attendanceRunning = true;
        statusText.textContent = "Recognition running.";
        recognizeLoop();
    } catch (error) {
        toast("Unable to open camera.", "error");
    }
});

document.getElementById("stopAttendance").addEventListener("click", () => {
    attendanceRunning = false;
    clearTimeout(recognitionTimer);
    stopVideo(video);
    drawBoxes(video, overlay, []);
    statusText.textContent = "Camera stopped.";
});

loadCameras(cameraSelect);
