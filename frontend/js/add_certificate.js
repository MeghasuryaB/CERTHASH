// ── AUTH GUARD ─────────────────────────────
const token = localStorage.getItem("admin_token");
if (!token) {
  window.location.href = "login.html";
}

// ── HELPER: authenticated fetch ────────────
async function authFetch(url, options = {}) {
  const token = localStorage.getItem("admin_token");
  options.headers = {
    ...options.headers,
    "Content-Type": "application/json",
    Authorization: `Bearer ${token}`,
  };
  const response = await fetch(url, options);

  // If token expired, redirect to login
  if (response.status === 401) {
    localStorage.removeItem("admin_token");
    window.location.href = "login.html";
    return;
  }
  return response;
}

// ─────────────────────────────────────────
// ADD SUBJECT ROW
// ─────────────────────────────────────────
let rowCount = 0;

function addSubjectRow() {
  rowCount++;
  const tbody = document.getElementById("subjectTableBody");

  const row = document.createElement("tr");
  row.id = `row_${rowCount}`;
  row.innerHTML = `
        <td>${rowCount}</td>
        <td><input type="text" placeholder="e.g. CS3401" id="course_code_${rowCount}"></td>
        <td><input type="text" placeholder="e.g. Algorithms" id="course_title_${rowCount}"></td>
        <td><input type="number" placeholder="e.g. 4" id="credits_${rowCount}"></td>
        <td>
            <select id="letter_grade_${rowCount}">
                <option value="">Grade</option>
                <option value="O">O</option>
                <option value="A+">A+</option>
                <option value="A">A</option>
                <option value="B+">B+</option>
                <option value="B">B</option>
                <option value="C">C</option>
                <option value="U">U</option>
                <option value="RA">RA</option>
                <option value="W">W</option>
            </select>
        </td>
        <td><input type="number" step="0.01" placeholder="e.g. 9" id="grade_point_${rowCount}"></td>
        <td>
            <select id="result_${rowCount}">
                <option value="">Result</option>
                <option value="Pass">Pass</option>
                <option value="Fail">Fail</option>
                <option value="Absent">Absent</option>
                <option value="Withheld">Withheld</option>
            </select>
        </td>
        <td>
            <button onclick="removeRow(${rowCount})"
                style="background:red; color:white; border:none;
                padding:5px 10px; border-radius:4px; cursor:pointer;">
                ✕
            </button>
        </td>
    `;
  tbody.appendChild(row);
}

// ─────────────────────────────────────────
// REMOVE SUBJECT ROW
// ─────────────────────────────────────────
function removeRow(id) {
  const row = document.getElementById(`row_${id}`);
  if (row) row.remove();
}

// ─────────────────────────────────────────
// SUBMIT CERTIFICATE
// ─────────────────────────────────────────
async function submitCertificate() {
  const msgDiv = document.getElementById("submitMessage");
  msgDiv.style.color = "#666";
  msgDiv.innerText = "⏳ Saving certificate...";

  // Collect student details
  const register_number = document
    .getElementById("register_number")
    .value.trim();
  const name = document.getElementById("name").value.trim();
  const gender = document.getElementById("gender").value;
  const date_of_birth = document.getElementById("date_of_birth").value;
  const programme = document.getElementById("programme").value.trim();
  const branch = document.getElementById("branch").value.trim();
  const regulation = document.getElementById("regulation").value.trim();

  // Collect certificate details
  const sl_no = document.getElementById("sl_no").value.trim();
  const folio_no = document.getElementById("folio_no").value.trim();
  const semester = document.getElementById("semester").value;
  const month_year_of_exam = document
    .getElementById("month_year_of_exam")
    .value.trim();
  const date_of_publication = document.getElementById(
    "date_of_publication",
  ).value;
  const credits_registered =
    document.getElementById("credits_registered").value;
  const credits_earned = document.getElementById("credits_earned").value;
  const grade_points_earned = document.getElementById(
    "grade_points_earned",
  ).value;
  const gpa = document.getElementById("gpa").value;
  const cgpa = document.getElementById("cgpa").value;

  // Validation
  if (
    !register_number ||
    !name ||
    !gender ||
    !date_of_birth ||
    !programme ||
    !branch ||
    !regulation
  ) {
    msgDiv.style.color = "red";
    msgDiv.innerText = "❌ Please fill all Student Details!";
    return;
  }

  if (
    !sl_no ||
    !folio_no ||
    !semester ||
    !month_year_of_exam ||
    !date_of_publication ||
    !credits_registered ||
    !credits_earned ||
    !grade_points_earned ||
    !gpa ||
    !cgpa
  ) {
    msgDiv.style.color = "red";
    msgDiv.innerText = "❌ Please fill all Certificate Details!";
    return;
  }

  // Collect subject rows
  const subjects = [];
  const rows = document
    .getElementById("subjectTableBody")
    .querySelectorAll("tr");

  if (rows.length === 0) {
    msgDiv.style.color = "red";
    msgDiv.innerText = "❌ Please add at least one subject!";
    return;
  }

  let subjectError = false;
  rows.forEach((row) => {
    const id = row.id.split("_")[1];
    const course_code = document
      .getElementById(`course_code_${id}`)
      .value.trim();
    const course_title = document
      .getElementById(`course_title_${id}`)
      .value.trim();
    const credits = document.getElementById(`credits_${id}`).value;
    const letter_grade = document.getElementById(`letter_grade_${id}`).value;
    const grade_point = document.getElementById(`grade_point_${id}`).value;
    const result = document.getElementById(`result_${id}`).value;

    if (!course_code || !course_title || !credits || !letter_grade || !result) {
      subjectError = true;
    }

    subjects.push({
      course_code,
      course_title,
      credits: parseFloat(credits),
      letter_grade,
      grade_point: parseFloat(grade_point),
      result,
    });
  });

  if (subjectError) {
    msgDiv.style.color = "red";
    msgDiv.innerText = "❌ Please fill all Subject details completely!";
    return;
  }

  // Build final payload
  const payload = {
    register_number,
    name,
    gender,
    date_of_birth,
    programme,
    branch,
    regulation,
    sl_no,
    folio_no,
    semester,
    month_year_of_exam,
    date_of_publication,
    credits_registered: parseFloat(credits_registered),
    credits_earned: parseFloat(credits_earned),
    grade_points_earned: parseFloat(grade_points_earned),
    gpa: parseFloat(gpa),
    cgpa: parseFloat(cgpa),
    subjects,
  };

  // ── Send to backend using authFetch (JWT protected) ──
  try {
    const response = await authFetch("http://127.0.0.1:5000/add", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    // authFetch returns undefined if 401 (redirects to login)
    if (!response) return;

    const result = await response.json();

    if (result.success) {
      msgDiv.style.color = "green";
      msgDiv.innerHTML = `
        ✅ Certificate saved successfully!<br><br>
        <strong>Folio No:</strong> ${result.folio_no}<br><br>
        <strong>Certificate Hash:</strong><br>
        <small style="word-break:break-all;">${result.certificate_hash}</small>
      `;
    } else {
      msgDiv.style.color = "red";
      msgDiv.innerText = `❌ Error: ${result.message}`;
    }
  } catch (error) {
    msgDiv.style.color = "red";
    msgDiv.innerText = `❌ Could not connect to server. Make sure Flask is running!`;
  }
}

// Add 6 subject rows by default on page load
window.onload = function () {
  for (let i = 0; i < 6; i++) {
    addSubjectRow();
  }
};
