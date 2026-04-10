from fastapi import APIRouter, HTTPException, Header, Depends
from pydantic import BaseModel
from backend.database.db import get_conn
from backend.permissions.check import verify_permission
from backend.logs.logger import get_system_logs, save_log

router = APIRouter()

def get_current_username(x_username: str = Header(None)):
    if not x_username:
        raise HTTPException(status_code=401, detail="Missing auth header x-username")
    return x_username

@router.get("/logs")
def get_logs_api(username: str = Depends(get_current_username)):
    verify_permission(username, "can_view_logs")
    logs = get_system_logs()
    save_log(username, "Viewed System Logs", "LOGS")
    return {"logs": logs}

class LogEntry(BaseModel):
    message: str
    resource: str

@router.post("/logs")
def post_log_api(data: LogEntry, username: str = Depends(get_current_username)):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    
    if not row or row[0] not in ["admin", "ai_agent"]:
        raise HTTPException(status_code=403, detail="Only Admin or AI Agent can post direct logs.")

    save_log(username, data.message, data.resource)
    return {"status": "success"}

# Retrofit legacy logs compatibility
@router.get("/api/logs")
def get_legacy_logs():
    logs = get_system_logs()
    return {"logs": logs}
