const API_BASE = "http://127.0.0.1:5000/api";

const registrationForm = document.getElementById("registrationForm");
const messageElement = document.getElementById("message");
const studentTableBody = document.getElementById("studentTableBody");
const refreshBtn = document.getElementById("refreshBtn");

function setMessage(text, type = "success") {
    messageElement.textContent = text;
    messageElement.className = type;
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
}

async function loadStudents() {
    try {
        const response = await fetch(`${API_BASE}/students`);
        const students = await response.json();

        if (!response.ok) {
            throw new Error(students.message || "Could not fetch students");
        }

        if (!students.length) {
            studentTableBody.innerHTML = `
                <tr>
                    <td colspan="6">No students registered yet.</td>
                </tr>
            `;
            return;
        }

        studentTableBody.innerHTML = students
            .map(
                (student) => `
                    <tr>
                        <td>${student.id}</td>
                        <td>${escapeHtml(student.full_name)}</td>
                        <td>${escapeHtml(student.email)}</td>
                        <td>${escapeHtml(student.phone)}</td>
                        <td>${escapeHtml(student.course)}</td>
                        <td>
                            <button class="delete-btn" onclick="deleteStudent(${student.id})">
                                Delete
                            </button>
                        </td>
                    </tr>
                `
            )
            .join("");
    } catch (error) {
        setMessage(error.message, "error");
    }
}

registrationForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    setMessage("");

    const payload = {
        full_name: registrationForm.full_name.value.trim(),
        email: registrationForm.email.value.trim(),
        phone: registrationForm.phone.value.trim(),
        course: registrationForm.course.value.trim(),
    };

    if (!payload.full_name || !payload.email || !payload.phone || !payload.course) {
        setMessage("Please fill all fields.", "error");
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/students`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        });

        const result = await response.json();
        if (!response.ok) {
            throw new Error(result.message || "Registration failed");
        }

        registrationForm.reset();
        setMessage(result.message || "Student registered successfully", "success");
        await loadStudents();
    } catch (error) {
        setMessage(error.message, "error");
    }
});

async function deleteStudent(studentId) {
    const shouldDelete = window.confirm("Are you sure you want to delete this student?");
    if (!shouldDelete) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/students/${studentId}`, {
            method: "DELETE",
        });
        const result = await response.json();
        if (!response.ok) {
            throw new Error(result.message || "Delete failed");
        }

        setMessage(result.message, "success");
        await loadStudents();
    } catch (error) {
        setMessage(error.message, "error");
    }
}

refreshBtn.addEventListener("click", loadStudents);
loadStudents();
