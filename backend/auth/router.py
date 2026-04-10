from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.database.db import get_conn
from backend.logs.logger import save_log

router = APIRouter()

class LoginRequest(BaseModel):
    username: str
    password: str

@router.post("/login")
def login(data: LoginRequest):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT username, role, password FROM users WHERE username = ?", (data.username,))
    row = cursor.fetchone()
    conn.close()

    if not row:
        save_log(data.username, "Login Failed (Invalid ID)", "AUTH")
        return {"status": "failed", "message": "Invalid ID"}

    if row[2] is None or row[2] == "":
        return {"status": "failed", "message": "Password not set. Please create your password first."}

    if row[2] != data.password:
        save_log(data.username, "Login Failed (Bad Password)", "AUTH")
        return {"status": "failed", "message": "Invalid password"}

    save_log(row[0], "Login Success", "AUTH")
    return {
        "status": "success",
        "username": row[0],
        "role": row[1],
        "message": "Login successful"
    }

class SetPasswordRequest(BaseModel):
    username: str
    new_password: str

@router.post("/set-password")
def set_password(data: SetPasswordRequest):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT username, password FROM users WHERE username = ?", (data.username,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return {"status": "failed", "message": "Invalid user ID"}

    if row[1] is not None and row[1] != "":
        conn.close()
        return {"status": "failed", "message": "Password already set"}

    cursor.execute("UPDATE users SET password = ? WHERE username = ?", (data.new_password, data.username))
    conn.commit()
    conn.close()
    
    save_log(data.username, "Set Password", "AUTH")
    return {"status": "success", "message": "Password set"}
