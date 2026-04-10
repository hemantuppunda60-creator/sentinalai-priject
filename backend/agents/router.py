from fastapi import APIRouter, HTTPException, Header, Depends
from pydantic import BaseModel
from backend.database.db import get_conn
from backend.permissions.check import verify_permission
from backend.logs.logger import save_log
import random
from datetime import datetime, timedelta

router = APIRouter()

def get_current_username(x_username: str = Header(None)):
    if not x_username:
        raise HTTPException(status_code=401, detail="Missing auth header x-username")
    return x_username

@router.get("/alerts")
def get_alerts(username: str = Depends(get_current_username)):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT id, alert_type, severity, affected_user, system_affected, date, description FROM alerts ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()

    alerts = [{"id": r[0], "alert_type": r[1], "severity": r[2], "affected_user": r[3], "system_affected": r[4], "date": r[5], "description": r[6]} for r in rows]
    return {"alerts": alerts}

class SimulateRequest(BaseModel):
    attack_type: str = "random"

@router.post("/simulate")
def post_simulate(data: SimulateRequest, username: str = Depends(get_current_username)):
    conn = get_conn()
    cursor = conn.cursor()
    
    attack_types = [
        ("Phishing", "High Risk", "Email Server", "Employee"),
        ("Malware", "High Risk", "Endpoints", "System"),
        ("Unauthorized Login", "Medium Risk", "Auth Service", "User"),
        ("Data Exfiltration", "Critical Risk", "Company Vault", "System"),
        ("Insider Threat", "High Risk", "File Server", "Employee")
    ]
    
    if data.attack_type == "random":
        attack = random.choice(attack_types)
    else:
        attack = next((a for a in attack_types if a[0].lower() == data.attack_type.lower()), attack_types[0])
    
    alert_type, severity, sys_aff, user_aff = attack
    desc = f"Simulated {alert_type} detected on {sys_aff}"
    now = datetime.now().isoformat()
    
    cursor.execute("""
        INSERT INTO alerts (alert_type, severity, affected_user, system_affected, date, description)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (alert_type, severity, user_aff, sys_aff, now, desc))
    
    conn.commit()
    conn.close()

    save_log(username, f"Triggered Simulation: {alert_type}", "AGENTS")
    return {"status": "success", "alert_type": alert_type, "severity": severity, "time": now}

class SimulateDefenseRequest(BaseModel):
    defense_type: str = "Auto-Isolate Endpoint"

@router.post("/simulate-defense")
def post_simulate_defense(data: SimulateDefenseRequest, username: str = Depends(get_current_username)):
    conn = get_conn()
    cursor = conn.cursor()
    
    defense = data.defense_type
    desc = f"SentinelAI autonomously deployed countermeasure: {defense}"
    now = datetime.now().isoformat()
    
    cursor.execute("""
        INSERT INTO alerts (alert_type, severity, affected_user, system_affected, date, description)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ("Defense Deployed", "Mitigated", "System", "Defense Router", now, desc))
    
    conn.commit()
    conn.close()

    save_log(username, f"Triggered Defense: {defense}", "AGENTS")
    return {"status": "success", "action": defense, "time": now}

@router.get("/dashboard-stats")
def get_dashboard_stats():
    conn = get_conn()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM employees")
    emp_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM company_vault")
    cust_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM alerts")
    total_alerts = cursor.fetchone()[0]
    
    cursor.execute("SELECT strftime('%Y-%m-%d %H:%M', date), COUNT(*) FROM alerts GROUP BY strftime('%Y-%m-%d %H:%M', date)")
    time_series = [{"time": r[0], "count": r[1]} for r in cursor.fetchall()]
    
    cursor.execute("SELECT alert_type, COUNT(*) FROM alerts GROUP BY alert_type")
    distribution = [{"type": r[0], "count": r[1]} for r in cursor.fetchall()]
    if not distribution:
        distribution = [{"type": "Phishing", "count": 0}, {"type": "Malware", "count": 0}, {"type": "Data Exfiltration", "count": 0}, {"type":"Insider Threat", "count": 0}]

    conn.close()

    cpu = random.randint(20, 85)
    mem = random.randint(40, 90)
    db = random.randint(10, 60)

    if total_alerts > 40:
        status = "CRITICAL"
    elif total_alerts > 10:
        status = "WARNING"
    else:
        status = "ACTIVE"

    return {
        "total_employees": emp_count,
        "total_customers": cust_count,
        "active_threats": total_alerts,
        "alerts_today": total_alerts,
        "system_health": {"cpu": cpu, "memory": mem, "db_load": db},
        "distribution": distribution,
        "time_series": time_series,
        "simulation_status": status
    }

# --- NEW EXTENSION + COMPANY ENDPOINTS ---

@router.get("/company-data")
def get_company_data(username: str = Depends(get_current_username)):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT customer_id, name, email, phone, address, account_type, data_sensitivity, risk_level FROM company_vault")
    rows = cursor.fetchall()
    conn.close()
    
    data = [{"customer_id": r[0], "name": r[1], "email": r[2], "phone": r[3], "address": r[4], "account_type": r[5], "data_sensitivity": r[6], "risk_level": r[7]} for r in rows]
    return {"status": "success", "company_data": data}

class ExtensionActivityRequest(BaseModel):
    employee_name: str
    department: str
    activity_type: str
    file_name: str
    url: str = ""
    risk_level: str
    timestamp: str = "auto"

@router.post("/extension-activity")
def post_extension_activity(data: ExtensionActivityRequest):
    conn = get_conn()
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    ts = now if data.timestamp == "auto" else data.timestamp
    
    cursor.execute("""
        INSERT INTO extension_logs (user_id, employee_name, department, activity_type, file_name, url, timestamp, risk_level) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, ("EMP_AUTO", data.employee_name, data.department, data.activity_type, data.file_name, data.url, ts, data.risk_level))
    conn.commit()
    
    if data.risk_level in ["High", "Critical"]:
        cursor.execute("INSERT INTO alerts (alert_type, severity, affected_user, system_affected, date, description) VALUES (?, ?, ?, ?, ?, ?)",
                       ("Browser Threat", "High Risk", data.employee_name, "Workstation", ts, f"Guard Extension flagged {data.activity_type}: {data.file_name}"))
        conn.commit()
    conn.close()
    return {"status": "success"}

@router.get("/extension-activity")
def get_extension_activity():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT id, user_id, employee_name, department, activity_type, file_name, url, timestamp, risk_level FROM extension_logs ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    logs = [{"id": r[0], "user_id": r[1], "employee_name": r[2], "department": r[3], "activity_type": r[4], "file_name": r[5], "url": r[6], "timestamp": r[7], "risk_level": r[8]} for r in rows]
    return {"status": "success", "logs": logs}

@router.get("/risk-score")
def get_risk_score():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM employees WHERE risk_level IN ('High', 'Critical')")
    row1 = cursor.fetchone()
    high_risk_emps = row1[0] if row1 else 0
    
    cursor.execute("SELECT COUNT(*) FROM company_vault WHERE risk_level IN ('High', 'Critical')")
    row2 = cursor.fetchone()
    high_risk_cust = row2[0] if row2 else 0

    cursor.execute("SELECT COUNT(*) FROM alerts WHERE severity != 'Mitigated'")
    row3 = cursor.fetchone()
    total_attacks = row3[0] if row3 else 0

    cursor.execute("SELECT COUNT(*) FROM alerts WHERE severity = 'Mitigated'")
    row4 = cursor.fetchone()
    total_defenses = row4[0] if row4 else 0

    conn.close()

    # Raw base risk before AI (Drops drastically when manually deploying defenses)
    base_vulnerability = max(15, min(85, 40 + (high_risk_emps * 10) + (high_risk_cust * 5) + total_attacks - (total_defenses * 5)))
    
    # After AI protection mitigates it natively
    ai_mitigation_factor = max(0.1, 0.3 - (total_defenses * 0.02)) 
    after_ai_risk = int(base_vulnerability * ai_mitigation_factor)

    return {
        "before_ai": {
            "overall": base_vulnerability,
            "vulnerability_score": max(5, min(90, base_vulnerability + 5)),
            "data_exposure": max(5, min(95, 30 + (high_risk_cust * 10) - (total_defenses * 2))),
            "insider_threat": max(5, min(80, 20 + (high_risk_emps * 15) - (total_defenses * 2))),
            "unauthorized_access": max(5, min(85, 25 + total_attacks - (total_defenses * 3)))
        },
        "after_ai": {
            "overall": after_ai_risk,
            "vulnerability_score": int(max(5, (base_vulnerability + 5)) * 0.25),
            "data_exposure": int(max(5, (30 + high_risk_cust * 10 - total_defenses * 2)) * 0.3),
            "insider_threat": int(max(5, (20 + high_risk_emps * 15 - total_defenses * 2)) * 0.35),
            "unauthorized_access": int(max(5, (25 + total_attacks - total_defenses * 3)) * 0.2)
        }
    }
