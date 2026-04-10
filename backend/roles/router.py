from fastapi import APIRouter, HTTPException, Header, Depends
from backend.database.db import get_conn
from backend.permissions.check import verify_permission
from backend.logs.logger import save_log

router = APIRouter()

# Dependency missing fallback logic
def get_current_username(x_username: str = Header(None)):
    if not x_username:
        raise HTTPException(status_code=401, detail="Missing auth header x-username")
    return x_username

@router.get("/users")
def get_users(username: str = Depends(get_current_username)):
    verify_permission(username, "can_manage_users")
    
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, name, email, role, created_at FROM users")
    rows = cursor.fetchall()
    conn.close()

    users = [{"id": r[0], "username": r[1], "name": r[2], "email": r[3], "role": r[4], "created_at": r[5]} for r in rows]
    save_log(username, "Viewed Users List", "ROLES")
    return {"users": users}

@router.get("/api/user-ids")
def get_user_ids():
    # Deprecated/Retrofit endpoint for existing frontend tabs that don't pass headers.
    # Safe to list, but obfuscates permissions.
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT username, role, password FROM users ORDER BY id")
    rows = cursor.fetchall()
    conn.close()

    users = []
    for row in rows:
        users.append({
            "username": row[0],
            "role": row[1],
            "password_set": row[2] is not None and row[2] != ""
        })
    return {"users": users}
