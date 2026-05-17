async function loadDashboard() {
    try {
        const data = await apiFetch("/api/dashboard");
        document.getElementById("totalStudents").textContent = data.total_students;
        document.getElementById("todayAttendance").textContent = data.today_attendance;
        document.getElementById("attendancePercentage").textContent = `${data.attendance_percentage}%`;
        const body = document.getElementById("recentLogs");
        body.innerHTML = "";
        if (!data.recent_logs.length) {
            body.innerHTML = `<tr><td colspan="5">No attendance logs yet.</td></tr>`;
            return;
        }
        data.recent_logs.forEach(row => {
            body.insertAdjacentHTML("beforeend", `
                <tr>
                    <td>${row.name}</td>
                    <td>${row.roll_no}</td>
                    <td>${row.date}</td>
                    <td>${row.time}</td>
                    <td>${row.status}</td>
                </tr>
            `);
        });
    } catch (error) {
        toast(error.message, "error");
    }
}

document.getElementById("refreshDashboard")?.addEventListener("click", loadDashboard);
loadDashboard();
