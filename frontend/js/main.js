// ─────────────────────────────────────────
// ON PAGE LOAD — CHECK URL FOR FOLIO NUMBER
// ─────────────────────────────────────────
window.onload = function () {
  const params = new URLSearchParams(window.location.search);
  const folio = params.get("folio");
  if (folio) {
    document.getElementById("search_folio").value = folio;
    searchCertificate();
  }
};

// ─────────────────────────────────────────
// SEARCH CERTIFICATE
// ─────────────────────────────────────────
async function searchCertificate() {
  const folio_no = document.getElementById("search_folio").value.trim();
  const errorDiv = document.getElementById("searchError");
  const certBox = document.getElementById("certificateBox");
  const token = localStorage.getItem("admin_token"); // ✅ FIXED KEY NAME

  // Reset
  errorDiv.innerText = "";
  certBox.style.display = "none";

  if (!folio_no) {
    errorDiv.innerText = "❌ Please enter a Folio Number!";
    return;
  }

  // Check if token exists
  if (!token) {
    errorDiv.style.color = "red";
    errorDiv.innerText = "❌ You are not logged in! Please login first.";
    setTimeout(() => {
      window.location.href = "login.html";
    }, 2000);
    return;
  }

  errorDiv.style.color = "#f9a825";
  errorDiv.innerText = "⏳ Loading certificate...";

  try {
    const response = await fetch(
      `http://127.0.0.1:5000/certificate/${folio_no}`,
      {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`, // ✅ JWT token sent
        },
      },
    );

    // Handle unauthorized
    if (response.status === 401 || response.status === 422) {
      errorDiv.style.color = "red";
      errorDiv.innerText = "❌ Session expired. Redirecting to login...";
      localStorage.removeItem("admin_token");
      setTimeout(() => {
        window.location.href = "login.html";
      }, 2000);
      return;
    }

    const data = await response.json();

    if (!data.success) {
      errorDiv.style.color = "red";
      errorDiv.innerText = `❌ No certificate found with Folio Number: ${folio_no}`;
      return;
    }

    errorDiv.innerText = "";
    const cert = data.certificate;

    // ── Fill Student Info ──────────────────────────────
    document.getElementById("cert_university").innerText =
      "Anna University, Chennai - 600 025";
    document.getElementById("cert_programme_branch").innerText =
      `${cert.programme} - ${cert.branch}`;
    document.getElementById("cert_name").innerText = cert.name || "-";
    document.getElementById("cert_register").innerText =
      cert.register_number || "-";
    document.getElementById("cert_gender").innerText = cert.gender || "-";
    document.getElementById("cert_dob").innerText =
      formatDate(cert.date_of_birth) || "-";
    document.getElementById("cert_programme").innerText = cert.programme || "-";
    document.getElementById("cert_branch").innerText = cert.branch || "-";
    document.getElementById("cert_regulation").innerText =
      cert.regulation || "-";
    document.getElementById("cert_semester").innerText =
      `Semester ${cert.semester}` || "-";
    document.getElementById("cert_month_year").innerText =
      cert.month_year_of_exam || "-";
    document.getElementById("cert_date_pub").innerText =
      formatDate(cert.date_of_publication) || "-";
    document.getElementById("cert_folio").innerText = cert.folio_no || "-";
    document.getElementById("cert_slno").innerText = cert.sl_no || "-";

    // ── Fill Subject Table ─────────────────────────────
    const tbody = document.getElementById("cert_subjects");
    tbody.innerHTML = "";

    if (cert.subjects && cert.subjects.length > 0) {
      cert.subjects.forEach((sub, index) => {
        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${index + 1}</td>
          <td>${sub.course_code || "-"}</td>
          <td style="text-align:left; padding-left:10px;">
            ${sub.course_title || "-"}
          </td>
          <td>${sub.credits || "-"}</td>
          <td>
            <span style="font-weight:700; color:${getGradeColor(sub.letter_grade)};">
              ${sub.letter_grade || "-"}
            </span>
          </td>
          <td>${sub.grade_point || "-"}</td>
          <td>
            <span style="font-weight:600; color:${sub.result === "Pass" ? "green" : "red"};">
              ${sub.result || "-"}
            </span>
          </td>
        `;
        tbody.appendChild(tr);
      });
    } else {
      tbody.innerHTML = `
        <tr>
          <td colspan="7" style="text-align:center; color:#666;">
            No subjects found
          </td>
        </tr>
      `;
    }

    // ── Fill Performance Summary ───────────────────────
    document.getElementById("cert_credits_reg").innerText =
      cert.credits_registered || "-";
    document.getElementById("cert_credits_earned").innerText =
      cert.credits_earned || "-";
    document.getElementById("cert_grade_points").innerText =
      cert.grade_points_earned || "-";
    document.getElementById("cert_gpa").innerText = cert.gpa || "-";
    document.getElementById("cert_cgpa").innerText = cert.cgpa || "-";

    // ── Fill Hash ──────────────────────────────────────
    document.getElementById("cert_hash").innerText =
      cert.certificate_hash || "-";

    // ── Fill QR Code ───────────────────────────────────
    if (cert.qr_code) {
      document.getElementById("cert_qr").src =
        `data:image/png;base64,${cert.qr_code}`;
    } else {
      document.getElementById("cert_qr").src = "";
      document.getElementById("cert_qr").alt = "QR Not Available";
    }

    // Show certificate
    certBox.style.display = "block";
    certBox.scrollIntoView({ behavior: "smooth" });
  } catch (error) {
    errorDiv.style.color = "red";
    errorDiv.innerText =
      "❌ Could not connect to server. Make sure Flask is running!";
  }
}

// ─────────────────────────────────────────
// HELPER — FORMAT DATE
// ─────────────────────────────────────────
function formatDate(dateStr) {
  if (!dateStr) return "-";
  const date = new Date(dateStr);
  if (isNaN(date)) return dateStr;
  return date.toLocaleDateString("en-IN", {
    day: "2-digit",
    month: "long",
    year: "numeric",
  });
}

// ─────────────────────────────────────────
// HELPER — GRADE COLOR
// ─────────────────────────────────────────
function getGradeColor(grade) {
  const colors = {
    O: "#1b5e20",
    "A+": "#2e7d32",
    A: "#388e3c",
    "B+": "#1565c0",
    B: "#1976d2",
    C: "#f57f17",
    U: "#c62828",
    RA: "#b71c1c",
    W: "#6d4c41",
  };
  return colors[grade] || "#333";
}

// ─────────────────────────────────────────
// ALLOW ENTER KEY TO TRIGGER SEARCH
// ─────────────────────────────────────────
document.addEventListener("DOMContentLoaded", function () {
  const input = document.getElementById("search_folio");
  if (input) {
    input.addEventListener("keypress", function (e) {
      if (e.key === "Enter") searchCertificate();
    });
  }
});
