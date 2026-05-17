function filters() {
    return new URLSearchParams({
        name: document.getElementById("filterName").value.trim(),
        roll_no: document.getElementById("filterRoll").value.trim(),
        date: document.getElementById("filterDate").value,
    });
}

async function loadRecords() {
    try {
        const data = await apiFetch(`/api/attendance?${filters()}`);
        const body = document.getElementById("attendanceTable");
        body.innerHTML = "";
        if (!data.records.length) {
            body.innerHTML = `<tr><td colspan="7">No records found.</td></tr>`;
            return;
        }
        data.records.forEach(row => {
            body.insertAdjacentHTML("beforeend", `
                <tr>
                    <td>${row.id}</td>
                    <td>${row.name}</td>
                    <td>${row.roll_no}</td>
                    <td>${row.date}</td>
                    <td>${row.time}</td>
                    <td>${row.status}</td>
                    <td><button class="danger-btn" data-delete="${row.id}">Delete</button></td>
                </tr>
            `);
        });
    } catch (error) {
        toast(error.message, "error");
    }
}

document.getElementById("attendanceTable").addEventListener("click", async event => {
    const id = event.target.dataset.delete;
    if (!id || !confirm("Delete this attendance record?")) return;
    try {
        await apiFetch(`/api/attendance/${id}`, { method: "DELETE" });
        toast("Record deleted.", "success");
        loadRecords();
    } catch (error) {
        toast(error.message, "error");
    }
});

document.getElementById("refreshRecords").addEventListener("click", loadRecords);
document.getElementById("exportCsv").addEventListener("click", () => {
    window.location.href = `/api/attendance/export/csv?${filters()}`;
});
document.getElementById("exportExcel").addEventListener("click", () => {
    window.location.href = `/api/attendance/export/excel?${filters()}`;
});

loadRecords();
