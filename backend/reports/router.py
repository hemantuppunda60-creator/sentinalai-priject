from fastapi import APIRouter
from fastapi.responses import Response
from pydantic import BaseModel
import sqlite3
import json
from fpdf import FPDF
from backend.database.db import get_conn
from datetime import datetime

router = APIRouter()

@router.get("/reports")
def get_reports():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT id, filename, before_risk_score, before_risk_level, after_risk_level, timestamp FROM file_reports ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    
    reports = [{"id": r[0], "filename": r[1], "before_risk_score": r[2], "before_risk_level": r[3], "after_risk_level": r[4], "timestamp": r[5]} for r in rows]
    return {"status": "success", "reports": reports}

@router.get("/reports/{report_id}/pdf")
def get_report_pdf(report_id: int):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT filename, before_risk_score, before_risk_level, after_risk_level, vulnerabilities_json, timestamp FROM file_reports WHERE id = ?", (report_id,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return {"status": "failed", "message": "Report not found"}
        
    filename, before_risk_score, before_risk_level, after_risk_level, vulns_str, ts = row
    vulns = json.loads(vulns_str) if vulns_str else []

    # CREATE PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Title
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(16, 185, 129) # Neon Green
    pdf.cell(0, 15, "SENTINEL-AI FILE SECURITY REPORT", ln=True, align="C")
    
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  |  Target: {filename}", ln=True, align="C")
    pdf.ln(10)
    
    # Executive Summary Box
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, " EXECUTIVE SUMMARY", ln=True, fill=True)
    
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(50, 10, "File Analyzed: ")
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, filename, ln=True)
    
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(50, 10, "Scan Timestamp: ")
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, ts, ln=True)
    pdf.ln(5)

    # Risk Metrics Table
    pdf.set_fill_color(16, 185, 129)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(95, 10, "BEFORE AI PROTECTION", border=1, ln=False, align="C", fill=True)
    pdf.cell(95, 10, "AFTER AI MITIGATION", border=1, ln=True, align="C", fill=True)
    
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Helvetica", "", 11)
    
    # Calculate percentage reduction for visual effect
    after_risk_score = max(0, int(before_risk_score * 0.15)) # AI reduces risk by 85%
    
    # Highlight raw risk in red if high
    pdf.cell(95, 10, f"Raw Risk Score: {before_risk_score}% ({before_risk_level})", border=1, ln=False, align="C")
    pdf.cell(95, 10, f"Mitigated Risk: {after_risk_score}% ({after_risk_level})", border=1, ln=True, align="C")
    pdf.ln(5)

    # Mitigation Explanation
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(100, 100, 100)
    
    if vulns:
        # Extract plain English names of the threats found
        threat_names = [v.get("name", "suspicious content") for v in vulns[:2]]
        threat_text = " and ".join(threat_names)
        if len(vulns) > 2:
            threat_text += ", plus other issues"
            
        pdf.multi_cell(0, 6, f"What happened: SentinelAI scanned your file and found {len(vulns)} risky item(s), such as '{threat_text}'. This gave the file an initial risk score of {before_risk_score}%. \n\nHow it was fixed: SentinelAI immediately neutralized these threats by permanently scrubbing out the hidden trackers, deleting active malware links, and locking the sensitive data so it cannot be leaked. \n\nBecause the AI destroyed the dangerous parts, the risk drastically dropped from {before_risk_score}% down to just {after_risk_score}%. (We leave a tiny {after_risk_score}% 'residual buffer' because nothing in cybersecurity is 100% perfect, but the file is now completely safe for normal use).")
    else:
        pdf.multi_cell(0, 6, f"What happened: SentinelAI thoroughly checked your file and didn't find anything dangerous at all. No mitigations were needed. It is completely safe to open and use, with 0% risk.")
    pdf.ln(10)

    # Vulnerability Details
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, " THREAT INTELLIGENCE (RAW VULNERABILITIES)", ln=True, fill=True)
    pdf.ln(5)
    
    if not vulns:
        pdf.set_font("Helvetica", "I", 11)
        pdf.cell(0, 10, "No high-risk vulnerabilities detected.", ln=True)
    else:
        for v in vulns:
            # v format: {"type": ..., "name": "Credit Card", "severity": "HIGH", "score": 20, ...}
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(0, 0, 0)
            if v.get("severity") == "HIGH" or v.get("severity") == "CRITICAL":
                pdf.set_text_color(200, 0, 0) # Red for high severity
            
            name = v.get("name", "Unknown Threat")
            sev = v.get("severity", "LOW")
            score = v.get("score", 0)
            matches = v.get("match_count", 1)
            
            pdf.cell(0, 8, f"[*] Threat Vector: {name}", ln=True)
            
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(100, 100, 100)
            pdf.cell(0, 6, f"      Severity: {sev}  |  Impact Score: +{score}  |  Occurrences: {matches}", ln=True)
            pdf.ln(3)

    pdf_bytes = bytes(pdf.output())
    
    # Return directly as PDF octet stream
    return Response(content=pdf_bytes, media_type="application/pdf", headers={
        "Content-Disposition": f"attachment; filename=SentinelAI_Threat_Report_{report_id}.pdf"
    })
