const BACKEND_URL = "http://127.0.0.1:8000";

function sendEvent(activityType, fileName, url, riskLevel, empName="Rahul Sharma", department="Backend Team") {
    const status = document.getElementById("status");
    status.innerText = "Transmitting to SentinelAI...";
    status.style.color = "#3b82f6";

    fetch(`${BACKEND_URL}/api/extension-activity`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            employee_name: empName,
            department: department,
            activity_type: activityType,
            file_name: fileName,
            url: url,
            risk_level: riskLevel,
            timestamp: "auto",
            user_id: "auto"
        })
    }).then(res => res.json())
      .then(data => {
          if(data.status === "success") {
              status.innerText = `[SUCCESS] Sent: ${activityType}`;
              status.style.color = riskLevel === "Low" ? "#10b981" : (riskLevel === "Medium" ? "#f59e0b" : "#ef4444");
          } else {
              throw new Error("Bad response");
          }
      }).catch(err => {
          status.innerText = "[ERROR] Backend unreachable";
          status.style.color = "#ef4444";
      });
}

document.getElementById("btnUploadOk").addEventListener("click", () => {
    sendEvent("File Upload", "sprint_planning.docx", "https://company-drive.local", "Low");
});

document.getElementById("btnUploadBad").addEventListener("click", () => {
    sendEvent("File Download", "keygen_crack.exe", "http://suspicious-domain.com", "High");
});

document.getElementById("btnCustomSubmit").addEventListener("click", () => {
    const empName = document.getElementById("empName").value || "Unknown Employee";
    const empDept = document.getElementById("empDept").value || "General";
    const actType = document.getElementById("actType").value;
    const fileName = document.getElementById("fileName").value || "N/A";
    const urlInput = document.getElementById("urlInput").value || "N/A";
    const riskLevel = document.getElementById("riskLevel").value;

    sendEvent(actType, fileName, urlInput, riskLevel, empName, empDept);
});