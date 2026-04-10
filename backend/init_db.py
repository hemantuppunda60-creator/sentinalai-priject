import sqlite3
import os

DB_PATH = "backend/company.db"

os.makedirs("backend", exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# ----------------------------
# USERS TABLE
# ----------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")

# ----------------------------
# SECURITY CONTROLS TABLE
# ----------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS security_controls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feature_name TEXT UNIQUE,
    enabled INTEGER DEFAULT 0
)
""")

# ----------------------------
# EMPLOYEES TABLE
# ----------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    department TEXT,
    joining_date TEXT,
    attendance TEXT DEFAULT 'None',
    team TEXT,
    salary REAL,
    position TEXT
)
""")

# ----------------------------
# DEFAULT USERS
# password = NULL initially
# ----------------------------
users = [
    ("hr001", None, "hr"),
    ("it001", None, "it"),
    ("admin001", None, "admin"),
    ("manager001", None, "manager")
]

for user in users:
    cursor.execute("""
    INSERT INTO users (username, password, role)
    SELECT ?, ?, ?
    WHERE NOT EXISTS (
        SELECT 1 FROM users WHERE username = ?
    )
    """, (user[0], user[1], user[2], user[0]))

# ----------------------------
# DEFAULT SECURITY CONTROLS
# ----------------------------
controls = [
    "rate_limiting",
    "mfa_enabled",
    "account_lock",
    "strong_pwd",
    "email_filtering",
    "download_monitoring"
]

for feature in controls:
    cursor.execute("""
    INSERT INTO security_controls (feature_name, enabled)
    SELECT ?, 0
    WHERE NOT EXISTS (
        SELECT 1 FROM security_controls WHERE feature_name = ?
    )
    """, (feature, feature))

# ----------------------------
# SAMPLE EMPLOYEES
# ----------------------------
sample_employees = [
    ("Rahul Sharma", "rahul@company.com", "9876543210", "Engineering", "2024-01-15", "None", "Backend Team", 65000, "Developer"),
    ("Priya Nair", "priya@company.com", "9876501234", "HR", "2023-08-10", "None", "HR Team", 55000, "HR Executive"),
    ("Arjun Verma", "arjun@company.com", "9876512345", "IT", "2022-11-20", "None", "IT Support Team", 60000, "System Engineer"),
    ("Meena Das", "meena@company.com", "9876523456", "Management", "2021-06-01", "None", "Operations Team", 90000, "Manager")
]

for emp in sample_employees:
    cursor.execute("""
    INSERT INTO employees (
        name, email, phone, department, joining_date, attendance, team, salary, position
    )
    SELECT ?, ?, ?, ?, ?, ?, ?, ?, ?
    WHERE NOT EXISTS (
        SELECT 1 FROM employees WHERE email = ?
    )
    """, (
        emp[0], emp[1], emp[2], emp[3], emp[4], emp[5], emp[6], emp[7], emp[8], emp[1]
    ))

conn.commit()
conn.close()

print("Database ready.")