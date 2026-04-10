from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
from datetime import datetime
import asyncio
import random

# Import our new RBAC routers
from backend.auth.router import router as auth_router
from backend.roles.router import router as roles_router
from backend.logs.router import router as logs_router
from backend.agents.router import router as agents_router
from backend.reports.router import router as reports_router

from backend.database.db import get_conn
from backend.permissions.check import verify_permission
from backend.logs.logger import save_log
from backend.scanner import analyze_content_input, analyze_download_input

app = FastAPI(title="SentinelAI Core API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Wire in RBAC Routers
app.include_router(auth_router, prefix="/api", tags=["Auth"])
app.include_router(roles_router, prefix="/api", tags=["Roles"])
app.include_router(logs_router, prefix="/api", tags=["Logs"])
app.include_router(agents_router, prefix="/api", tags=["Agents"])
app.include_router(reports_router, prefix="/api", tags=["Reports"])

# -----------------
# LEGACY ROUTES (Employees & Simulator state)
# Maintained for Frontend compatibility but retrofitted with RBAC
# -----------------

class ToggleRequest(BaseModel):
    feature: str

class DownloadMetadata(BaseModel):
    download_id: int | None = None
    filename: str = ""
    final_url: str = ""
    mime: str = ""
    file_size: int = 0
    source_url: str = ""

class EmployeeModel(BaseModel):
    actor_username: str
    name: str
    email: str
    phone: str
    department: str
    joining_date: str
    team: str
    salary: float
    position: str

class EmployeeUpdateModel(BaseModel):
    actor_username: str
    name: str
    email: str
    phone: str
    department: str
    joining_date: str
    attendance: str
    team: str
    salary: float
    position: str

@app.post("/api/reset-password")
def reset_password(data: dict):
    actor = data.get("actor_username", "")
    target = data.get("target_username", "")
    try:
        verify_permission(actor, "can_manage_users")
    except Exception:
        return {"status": "failed", "message": "Access Denied: missing can_manage_users permission"}

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM users WHERE username = ?", (target,))
    if not cursor.fetchone():
        conn.close()
        return {"status": "failed", "message": "Target user ID not found"}

    cursor.execute("UPDATE users SET password = NULL WHERE username = ?", (target,))
    conn.commit()
    conn.close()

    save_log(actor, f"Password reset for {target}", "AUTH")
    return {"status": "success", "message": f"Password reset for {target}"}

@app.get("/api/state")
def get_state():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT feature_name, enabled FROM security_controls")
    rows = cursor.fetchall()
    conn.close()
    state = {name: bool(enabled) for name, enabled in rows}
    
    total_controls = len(state)
    enabled_controls = sum(1 for v in state.values() if v)
    risk = round(100 - ((enabled_controls / total_controls) * 100)) if total_controls > 0 else 100
    
    return {"state": state, "risk_score": max(0, min(100, risk))}

@app.post("/api/toggle")
def toggle_feature(data: ToggleRequest):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT enabled FROM security_controls WHERE feature_name = ?", (data.feature,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return {"status": "failed", "message": "Invalid feature"}

    new_value = 0 if row[0] else 1
    cursor.execute("UPDATE security_controls SET enabled = ? WHERE feature_name = ?", (new_value, data.feature))
    conn.commit()
    conn.close()
    
    save_log("SYSTEM", f"Security toggle {data.feature} -> {bool(new_value)}", "SECURITY")
    return {"status": "success", "enabled": bool(new_value)}

@app.get("/api/employees/{username}")
def get_employees(username: str):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE username=?", (username,))
    if not cursor.fetchone():
        conn.close()
        return {"status": "failed", "message": "User not authenticated"}
    
    cursor.execute("SELECT id, emp_id, full_name, department, role, access_level, email, phone, location, system_permissions, last_login, risk_level, status FROM employees ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()

    employees = [{"id": r[0], "emp_id": r[1], "full_name": r[2], "department": r[3], "role": r[4], "access_level": r[5], "email": r[6], "phone": r[7], "location": r[8], "system_permissions": r[9], "last_login": r[10], "risk_level": r[11], "status": r[12]} for r in rows]
    return {"status": "success", "employees": employees}

@app.post("/api/employees")
def add_employee(data: dict):
    actor = data.get("actor_username", "")
    try:
        verify_permission(actor, "can_modify_data")
    except Exception:
        return {"status": "failed", "message": "RBAC Denied: Only users with can_modify_data can add employees"}

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO employees (emp_id, full_name, department, role, access_level, email, phone, location, system_permissions, last_login, risk_level, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (data.get("emp_id"), data.get("full_name"), data.get("department"), data.get("role"), data.get("access_level"), data.get("email"), data.get("phone"), data.get("location"), data.get("system_permissions"), data.get("last_login", "Never"), data.get("risk_level", "Low"), data.get("status", "Active")))
    conn.commit()
    conn.close()

    save_log(actor, f"Added employee {data.get('full_name')}", "EMPLOYEES")
    return {"status": "success", "message": "Employee added successfully"}

@app.delete("/api/employees/{emp_id}/{username}")
def delete_employee(emp_id: int, username: str):
    try:
        verify_permission(username, "can_modify_data")
    except Exception:
        return {"status": "failed", "message": "RBAC Denied: You cannot delete records."}

    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
    conn.commit()
    conn.close()

    save_log(username, f"Deleted employee internal ID {emp_id}", "EMPLOYEES")
    return {"status": "success", "message": "Employee deleted successfully"}

@app.post("/api/analyze-file")
async def analyze_file(file: UploadFile = File(...)):
    content_bytes = await file.read()
    try:
        content = content_bytes.decode("utf-8", errors="ignore")
    except:
        content = ""
    analysis = analyze_content_input(file.filename, content)
    
    # Generate Database Log for PDF Reports
    conn = get_conn()
    cursor = conn.cursor()
    
    before_score = analysis.get("risk_score", 0)
    before_level = analysis.get("risk_level", "LOW")
    after_level = "Mitigated (Low Risk)" if before_score >= 35 else "Low Risk"
    vuln_json = json.dumps(analysis.get("findings", []))
    now = datetime.now().isoformat()
    
    cursor.execute("""
        INSERT INTO file_reports (filename, before_risk_score, before_risk_level, after_risk_level, vulnerabilities_json, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (file.filename, before_score, before_level, after_level, vuln_json, now))
    conn.commit()
    conn.close()
    
    save_log("SCANNER", f"File analyzed: {file.filename} risk={analysis['risk_level']}", "SCANNER")
    return {"filename": file.filename, **analysis}

@app.post("/api/analyze-download-metadata")
def analyze_download_metadata(data: DownloadMetadata):
    analysis = analyze_download_input(data.filename, data.source_url, data.mime, data.file_size)
    save_log("SCANNER", f"Download analyzed: {data.filename} risk={analysis['risk_level']}", "SCANNER")
    return {"download_id": data.download_id, "filename": data.filename, **analysis}

# -----------------
# 24/7 AUTONOMOUS WARGAME ENGINE
# -----------------
async def autonomous_wargame_engine():
    """Permanent Red Team vs Blue Team Background Simulation"""
    attack_types = [
        ("Phishing", "High Risk", "Email Server", "Employee"),
        ("Malware", "High Risk", "Endpoints", "System"),
        ("Unauthorized Login", "Medium Risk", "Auth Service", "User"),
        ("Data Exfiltration", "Critical Risk", "Company Vault", "System"),
        ("Zero-Day Exploit", "Critical Risk", "Core Database", "System"),
    ]
    defense_options = [
        "Auto-Isolate Endpoint", 
        "Block IP Range", 
        "Force Multi-Factor Auth", 
        "Lock User Accounts", 
        "Deploy Honeytoken", 
        "Sanitize Network",
        "Kill Malicious Processes",
        "Sever Network Uplink"
    ]
    
    while True:
        # Prowl randomly before launching an autonomous network attack
        await asyncio.sleep(random.randint(15, 30))
        
        attack = random.choice(attack_types)
        alert_type, severity, sys_aff, user_aff = attack
        desc_atk = f"AUTONOMOUS ATTACK: {alert_type} detected targeting {sys_aff}"
        now_atk = datetime.now().isoformat()
        
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO alerts (alert_type, severity, affected_user, system_affected, date, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (alert_type, severity, user_aff, sys_aff, now_atk, desc_atk))
        conn.commit()
        conn.close()
        
        # Protective AI responds almost instantly to neutralize the threat
        await asyncio.sleep(random.uniform(1.0, 3.0))
        
        defense = random.choice(defense_options)
        desc_def = f"AUTONOMOUS DEFENSE: Sentinel AI blocked {alert_type} via {defense}"
        now_def = datetime.now().isoformat()
        
        conn = get_conn()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO alerts (alert_type, severity, affected_user, system_affected, date, description)
            VALUES (?, ?, ?, ?, ?, ?)
        """, ("Defense Deployed", "Mitigated", "System", "Autonomous Defender", now_def, desc_def))
        conn.commit()
        conn.close()

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(autonomous_wargame_engine())