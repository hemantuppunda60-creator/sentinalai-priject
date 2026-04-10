import sqlite3
import os
from datetime import datetime
from backend.database.db import get_conn

def init_db():
    conn = get_conn()
    cursor = conn.cursor()

    # Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT,
        created_at TEXT
    )
    """)

    # Permissions Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS permissions (
        role TEXT PRIMARY KEY,
        can_view_alerts INTEGER DEFAULT 0,
        can_modify_data INTEGER DEFAULT 0,
        can_delete_logs INTEGER DEFAULT 0,
        can_manage_users INTEGER DEFAULT 0,
        can_view_logs INTEGER DEFAULT 0
    )
    """)

    # Alerts Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        alert_type TEXT,
        severity TEXT,
        affected_user TEXT,
        system_affected TEXT,
        date TEXT,
        description TEXT
    )
    """)

    # Security Controls
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS security_controls (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        feature_name TEXT UNIQUE,
        enabled INTEGER DEFAULT 0
    )
    """)

    # EMPLOYEES TABLE (Expanded)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id TEXT UNIQUE,
        full_name TEXT NOT NULL,
        department TEXT,
        role TEXT,
        access_level TEXT,
        email TEXT,
        phone TEXT,
        location TEXT,
        system_permissions TEXT,
        last_login TEXT,
        risk_level TEXT,
        status TEXT
    )
    """)

    # COMPANY VAULT TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS company_vault (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id TEXT UNIQUE,
        name TEXT,
        email TEXT,
        phone TEXT,
        address TEXT,
        account_type TEXT,
        data_sensitivity TEXT,
        risk_level TEXT
    )
    """)

    # EXTENSION ACTIVITY TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS extension_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT,
        employee_name TEXT,
        department TEXT,
        activity_type TEXT,
        file_name TEXT,
        url TEXT,
        timestamp TEXT,
        risk_level TEXT
    )
    """)

    # PDF REPORTS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS file_reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT,
        before_risk_score INTEGER,
        before_risk_level TEXT,
        after_risk_level TEXT,
        vulnerabilities_json TEXT,
        timestamp TEXT
    )
    """)

    roles = [
        ("admin", 1, 1, 1, 1, 1),
        ("hr_team", 0, 1, 0, 0, 0),
        ("backend_team", 0, 0, 0, 0, 1),
        ("security_team", 1, 0, 0, 0, 1),
        ("it_support", 1, 0, 0, 0, 1),
        ("auditor", 0, 0, 0, 0, 1),
        ("employee", 0, 0, 0, 0, 0),
        ("ai_agent", 0, 0, 0, 0, 0)
    ]
    for r in roles:
        cursor.execute("INSERT OR IGNORE INTO permissions VALUES (?, ?, ?, ?, ?, ?)", r)

    users = [
        ("admin", "Admin System", "admin@company.com", "1234", "admin"),
        ("hr", "HR Team", "hr@company.com", "1234", "hr_team"),
        ("backend", "Backend Team", "backend@company.com", "1234", "backend_team"),
        ("security", "Security Team", "security@company.com", "1234", "security_team"),
        ("it", "IT Support", "it@company.com", "1234", "it_support"),
        ("auditor", "Auditor", "auditor@company.com", "1234", "auditor"),
        ("employee", "Employee", "employee@company.com", "1234", "employee"),
        ("agent001", "AI Agent", "agent@company.com", "1234", "ai_agent")
    ]
    
    # Dummy Employees
    emps = [
        ("EMP001", "Rahul Sharma", "Backend Team", "Senior Backend Dev", "Level 4", "rahul@company.com", "9876543210", "Bangalore", "DB_READ_WRITE, SERVER_ADMIN", "2026-04-10 09:00", "Low", "Active"),
        ("EMP002", "Priya Nair", "HR Team", "HR Manager", "Level 3", "priya@company.com", "9876501234", "Mumbai", "EMPLOYEE_DB_READ_WRITE", "2026-04-10 09:30", "Low", "Active"),
        ("EMP003", "Arjun Verma", "Security Team", "SecOps Analyst", "Level 4", "arjun@company.com", "9876512345", "Delhi", "SECURITY_DB, ALERT_MGMT", "2026-04-10 08:45", "Medium", "Active"),
        ("EMP004", "Meena Das", "Admin", "CEO", "Level 5", "meena@company.com", "9876523456", "Bangalore", "FULL_ACCESS", "2026-04-10 10:15", "High", "Active"),
        ("EMP005", "John Doe", "Finance", "Accountant", "Level 2", "john@company.com", "8876543210", "Pune", "FINANCE_DB_READ", "2026-04-09 17:00", "Low", "Active"),
        ("EMP006", "Alice Smith", "Customer Support", "Support Lead", "Level 2", "alice@company.com", "7876543210", "Hyderabad", "CRM_READ_WRITE", "2026-04-10 08:00", "Low", "Active"),
        ("EMP007", "Bob Johnson", "DevOps", "SRE", "Level 4", "bob@company.com", "6876543210", "Bangalore", "SERVER_ADMIN, PROD_ACCESS", "2026-04-10 09:10", "Medium", "Active"),
        ("EMP008", "Charlie Brown", "IT Support", "Helpdesk Agent", "Level 2", "charlie@company.com", "5876543210", "Mumbai", "IT_TICKETS_RW", "2026-04-10 08:30", "Low", "Suspended")
    ]
    for e in emps:
        cursor.execute("INSERT OR IGNORE INTO employees (emp_id, full_name, department, role, access_level, email, phone, location, system_permissions, last_login, risk_level, status) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", e)

    # Dummy Company Vault Data
    vault = [
        ("CUST-901", "Acme Corp", "contact@acme.com", "555-0101", "123 Business Rd", "Enterprise", "High Sensitivity", "Low Risk"),
        ("CUST-902", "Globex", "admin@globex.com", "555-0202", "456 Tech Ave", "Pro", "Medium Sensitivity", "Medium Risk"),
        ("CUST-903", "Stark Ind", "pepper@stark.com", "555-0303", "789 Tower St", "Enterprise", "Critical Sensitivity", "High Risk")
    ]
    for c in vault:
        cursor.execute("INSERT OR IGNORE INTO company_vault (customer_id, name, email, phone, address, account_type, data_sensitivity, risk_level) VALUES (?,?,?,?,?,?,?,?)", c)

    now = datetime.now().isoformat()
    for u in users:
        cursor.execute("INSERT OR IGNORE INTO users (username, name, email, password, role, created_at) VALUES (?, ?, ?, ?, ?, ?)", (u[0], u[1], u[2], u[3], u[4], now))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Agentic DB Initialized")
