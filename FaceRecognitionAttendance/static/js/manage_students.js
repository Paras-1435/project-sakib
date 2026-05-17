let students = [];

async function loadStudents() {
    try {
        const search = encodeURIComponent(document.getElementById("studentSearch").value.trim());
        const data = await apiFetch(`/api/students?search=${search}`);
        students = data.students;
        const body = document.getElementById("studentsTable");
        body.innerHTML = "";
        if (!students.length) {
            body.innerHTML = `<tr><td colspan="6">No students found.</td></tr>`;
            return;
        }
        students.forEach(student => {
            body.insertAdjacentHTML("beforeend", `
                <tr>
                    <td>${student.name}</td>
                    <td>${student.roll_no}</td>
                    <td>${student.class_name}</td>
                    <td>${student.section}</td>
                    <td>${student.email || ""}</td>
                    <td><button class="secondary-btn" data-edit="${student.id}">Edit</button></td>
                </tr>
            `);
        });
    } catch (error) {
        toast(error.message, "error");
    }
}

function fillEditor(student) {
    document.getElementById("studentId").value = student.id;
    document.getElementById("editName").value = student.name;
    document.getElementById("editRoll").value = student.roll_no;
    document.getElementById("editClass").value = student.class_name;
    document.getElementById("editSection").value = student.section;
    document.getElementById("editEmail").value = student.email || "";
    document.getElementById("editPhone").value = student.phone || "";
}

function editorPayload() {
    return {
        name: document.getElementById("editName").value.trim(),
        roll_no: document.getElementById("editRoll").value.trim(),
        class_name: document.getElementById("editClass").value.trim(),
        section: document.getElementById("editSection").value.trim(),
        email: document.getElementById("editEmail").value.trim(),
        phone: document.getElementById("editPhone").value.trim(),
    };
}

document.getElementById("studentsTable").addEventListener("click", async event => {
    const id = Number(event.target.dataset.edit);
    if (!id) return;
    const student = students.find(item => item.id === id);
    if (!student) return;
    fillEditor(student);
    try {
        const images = await apiFetch(`/api/students/${id}/images`);
        document.getElementById("imageInfo").textContent = `${images.images.length} captured face images found.`;
    } catch (error) {
        document.getElementById("imageInfo").textContent = error.message;
    }
});

document.getElementById("editForm").addEventListener("submit", async event => {
    event.preventDefault();
    const id = document.getElementById("studentId").value;
    if (!id) {
        toast("Select a student first.", "error");
        return;
    }
    try {
        const data = await apiFetch(`/api/students/${id}`, {
            method: "PUT",
            body: JSON.stringify(editorPayload()),
        });
        toast(data.message, "success");
        loadStudents();
    } catch (error) {
        toast(error.message, "error");
    }
});

document.getElementById("deleteStudent").addEventListener("click", async () => {
    const id = document.getElementById("studentId").value;
    if (!id || !confirm("Delete this student and all captured images?")) return;
    try {
        await apiFetch(`/api/students/${id}`, { method: "DELETE" });
        toast("Student deleted.", "success");
        document.getElementById("editForm").reset();
        document.getElementById("imageInfo").textContent = "Select a student to view image count.";
        loadStudents();
    } catch (error) {
        toast(error.message, "error");
    }
});

document.getElementById("retrainModel").addEventListener("click", async () => {
    try {
        toast("Training model...", "info");
        const data = await apiFetch("/api/train", { method: "POST", body: "{}" });
        toast(`${data.message} ${data.training.trained_students} students trained.`, "success");
    } catch (error) {
        toast(error.message, "error");
    }
});

document.getElementById("refreshStudents").addEventListener("click", loadStudents);
loadStudents();
