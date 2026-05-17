const toastHost = document.getElementById("toastHost");

function toast(message, type = "info") {
    if (!toastHost) return;
    const item = document.createElement("div");
    item.className = `toast ${type}`;
    item.textContent = message;
    toastHost.appendChild(item);
    setTimeout(() => item.remove(), 4200);
}

async function apiFetch(url, options = {}) {
    const response = await fetch(url, {
        headers: { "Content-Type": "application/json", ...(options.headers || {}) },
        ...options,
    });
    const contentType = response.headers.get("content-type") || "";
    if (!contentType.includes("application/json")) {
        return response;
    }
    const data = await response.json();
    if (!response.ok || data.success === false) {
        throw new Error(data.message || "Request failed.");
    }
    return data;
}

function updateClock() {
    const clock = document.getElementById("clock");
    if (clock) {
        clock.textContent = new Date().toLocaleString();
    }
}

function initTheme() {
    const saved = localStorage.getItem("theme") || "dark";
    document.body.classList.toggle("light", saved === "light");
    const button = document.getElementById("themeToggle");
    if (!button) return;
    button.textContent = saved === "light" ? "Dark" : "Light";
    button.addEventListener("click", () => {
        const light = !document.body.classList.contains("light");
        document.body.classList.toggle("light", light);
        localStorage.setItem("theme", light ? "light" : "dark");
        button.textContent = light ? "Dark" : "Light";
    });
}

function initMenu() {
    const toggle = document.getElementById("menuToggle");
    if (!toggle) return;
    toggle.addEventListener("click", () => document.body.classList.toggle("menu-open"));
}

async function loadCameras(selectElement) {
    if (!navigator.mediaDevices?.enumerateDevices) return;
    await navigator.mediaDevices.getUserMedia({ video: true, audio: false }).then(stream => {
        stream.getTracks().forEach(track => track.stop());
    }).catch(() => {});
    const devices = await navigator.mediaDevices.enumerateDevices();
    const cameras = devices.filter(device => device.kind === "videoinput");
    selectElement.innerHTML = "";
    cameras.forEach((camera, index) => {
        const option = document.createElement("option");
        option.value = camera.deviceId;
        option.textContent = camera.label || `Camera ${index + 1}`;
        selectElement.appendChild(option);
    });
}

async function startVideo(video, deviceId) {
    if (video.srcObject) {
        video.srcObject.getTracks().forEach(track => track.stop());
    }
    const constraints = {
        video: deviceId ? { deviceId: { exact: deviceId } } : true,
        audio: false,
    };
    const stream = await navigator.mediaDevices.getUserMedia(constraints);
    video.srcObject = stream;
    await video.play();
    return stream;
}

function stopVideo(video) {
    if (video?.srcObject) {
        video.srcObject.getTracks().forEach(track => track.stop());
        video.srcObject = null;
    }
}

function captureFrame(video, canvas) {
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    return canvas.toDataURL("image/jpeg", 0.82);
}

function drawBoxes(video, canvas, faces = []) {
    canvas.width = video.clientWidth;
    canvas.height = video.clientHeight;
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const scaleX = canvas.width / (video.videoWidth || canvas.width);
    const scaleY = canvas.height / (video.videoHeight || canvas.height);
    faces.forEach(face => {
        const color = face.color === "green" ? "#22c55e" : "#ef4444";
        const box = face.box;
        const x = box.left * scaleX;
        const y = box.top * scaleY;
        const w = box.width * scaleX;
        const h = box.height * scaleY;
        ctx.strokeStyle = color;
        ctx.lineWidth = 3;
        ctx.strokeRect(x, y, w, h);
        const label = face.roll_no ? `${face.name} (${face.roll_no})` : face.name;
        ctx.font = "700 15px Segoe UI";
        const textWidth = ctx.measureText(label).width + 14;
        ctx.fillStyle = color;
        ctx.fillRect(x, Math.max(0, y - 30), textWidth, 28);
        ctx.fillStyle = "#ffffff";
        ctx.fillText(label, x + 7, Math.max(19, y - 10));
    });
}

function beep() {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) return;
    const ctx = new AudioContext();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.frequency.value = 880;
    gain.gain.value = 0.08;
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    setTimeout(() => {
        osc.stop();
        ctx.close();
    }, 140);
}

setInterval(updateClock, 1000);
updateClock();
initTheme();
initMenu();
