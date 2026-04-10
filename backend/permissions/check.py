from fastapi import HTTPException
from backend.database.db import get_conn

def get_role_permissions(role: str):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM permissions WHERE role = ?", (role,))
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        return None
    return {
        "can_view_alerts": bool(row[1]),
        "can_modify_data": bool(row[2]),
        "can_delete_logs": bool(row[3]),
        "can_manage_users": bool(row[4]),
        "can_view_logs": bool(row[5])
    }

def verify_permission(username: str, permission_key: str):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=401, detail="User not found")
    
    perms = get_role_permissions(row[0])
    if not perms or not perms.get(permission_key):
        raise HTTPException(status_code=403, detail=f"Access denied: missing {permission_key}")
    return True
