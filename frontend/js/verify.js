async function verifyCertificate() {
  const folio_no = document.getElementById("folio_no").value.trim();
  const cert_hash = document.getElementById("cert_hash").value.trim();
  const resultBox = document.getElementById("result-box");

  // Reset result box
  resultBox.style.display = "none";
  resultBox.className = "verify-result";

  // Input validation
  if (!folio_no || !cert_hash) {
    resultBox.style.display = "block";
    resultBox.classList.add("invalid");
    resultBox.innerHTML = `⚠️ Please enter both Folio Number and Certificate Hash.`;
    return;
  }

  // Show loading state
  resultBox.style.display = "block";
  resultBox.classList.add("loading");
  resultBox.innerHTML = `⏳ Verifying certificate and checking blockchain...`;

  try {
    // ── STEP 1: Verify certificate hash ──────────────────
    const verifyRes = await fetch(`http://127.0.0.1:5000/verify`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ folio_no, cert_hash }),
    });
    const data = await verifyRes.json();

    // Reset classes
    resultBox.className = "verify-result";
    resultBox.style.display = "block";

    // ── GENUINE ──────────────────────────────────────────
    if (data.status === "genuine") {
      // STEP 2: Fetch block info for this certificate
      let blockInfo = "N/A";
      let blockHash = "N/A";
      let prevHash = "N/A";
      let blockTime = "N/A";

      try {
        const blockRes = await fetch(
          `http://127.0.0.1:5000/chain/block/${folio_no}`,
        );
        const blockData = await blockRes.json();

        if (blockData.success) {
          blockInfo = `#${blockData.block.block_index}`;
          blockHash = blockData.block.block_hash;
          prevHash = blockData.block.previous_hash;
          blockTime = blockData.block.timestamp;
        }
      } catch (e) {
        console.warn("Block fetch failed:", e);
      }

      // STEP 3: Validate entire chain
      let chainStatus = "⚠️ Could not check";
      let chainClass = "chain-unknown";
      let totalBlocks = "N/A";

      try {
        const chainRes = await fetch(`http://127.0.0.1:5000/chain/validate`);
        const chainData = await chainRes.json();

        if (chainData.valid) {
          chainStatus = `✅ Intact &amp; Untampered`;
          chainClass = "chain-valid";
          totalBlocks = chainData.total_blocks;
        } else {
          chainStatus = `❌ ${chainData.message}`;
          chainClass = "chain-invalid";
        }
      } catch (e) {
        console.warn("Chain validation failed:", e);
      }

      resultBox.classList.add("valid");
      resultBox.innerHTML = `
        <h3>✅ Certificate is Genuine!</h3>

        <div class="cert-details">
          <table class="result-table">
            <tr>
              <td><strong>Name</strong></td>
              <td>${data.certificate.name}</td>
            </tr>
            <tr>
              <td><strong>Folio No</strong></td>
              <td>${data.certificate.folio_no}</td>
            </tr>
            <tr>
              <td><strong>Register No</strong></td>
              <td>${data.certificate.register_number}</td>
            </tr>
            <tr>
              <td><strong>Programme</strong></td>
              <td>${data.certificate.programme}</td>
            </tr>
            <tr>
              <td><strong>Branch</strong></td>
              <td>${data.certificate.branch}</td>
            </tr>
            <tr>
              <td><strong>Semester</strong></td>
              <td>${data.certificate.semester}</td>
            </tr>
            <tr>
              <td><strong>CGPA</strong></td>
              <td>${data.certificate.cgpa}</td>
            </tr>
            <tr>
              <td><strong>Exam</strong></td>
              <td>${data.certificate.month_year_of_exam}</td>
            </tr>
          </table>
        </div>

        <div class="blockchain-info ${chainClass}">
          <h4>⛓️ Blockchain Record</h4>
          <table class="result-table">
            <tr>
              <td><strong>Block Number</strong></td>
              <td>${blockInfo}</td>
            </tr>
            <tr>
              <td><strong>Timestamp</strong></td>
              <td>${blockTime}</td>
            </tr>
            <tr>
              <td><strong>Block Hash</strong></td>
              <td class="hash-text">${blockHash}</td>
            </tr>
            <tr>
              <td><strong>Previous Hash</strong></td>
              <td class="hash-text">${prevHash}</td>
            </tr>
            <tr>
              <td><strong>Chain Status</strong></td>
              <td>${chainStatus}</td>
            </tr>
            <tr>
              <td><strong>Total Blocks</strong></td>
              <td>${totalBlocks}</td>
            </tr>
          </table>
        </div>
      `;

      // ── TAMPERED ─────────────────────────────────────────
    } else if (data.status === "tampered") {
      resultBox.classList.add("invalid");
      resultBox.innerHTML = `
        <h3>❌ Certificate is Fake or Tampered!</h3><br>
        The hash does not match our records. This certificate may have been modified.<br><br>
        <strong>Folio No:</strong> ${folio_no}<br>
        <strong>Provided Hash:</strong> <span class="hash-text">${cert_hash}</span>
      `;

      // ── NOT FOUND ─────────────────────────────────────────
    } else if (data.status === "not_found") {
      resultBox.classList.add("invalid");
      resultBox.innerHTML = `
        <h3>❌ Certificate Not Found!</h3><br>
        No certificate exists with Folio Number: <strong>${folio_no}</strong>
      `;

      // ── UNEXPECTED ────────────────────────────────────────
    } else {
      resultBox.classList.add("invalid");
      resultBox.innerHTML = `⚠️ Unexpected error. Please try again.`;
    }
  } catch (error) {
    resultBox.className = "verify-result";
    resultBox.style.display = "block";
    resultBox.classList.add("invalid");
    resultBox.innerHTML = `❌ Error connecting to server. Make sure Flask is running.`;
  }
}
