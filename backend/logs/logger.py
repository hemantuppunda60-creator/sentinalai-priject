import os
from datetime import datetime

LOG_FILE = "backend/storage/logs.txt"

def save_log(actor: str, action: str, resource: str):
    os.makedirs("backend/storage", exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] [USER: {actor}] accessed [{resource}] - ACTION: {action}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_entry)

def get_system_logs():
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        return [line.strip() for line in f.readlines()[-100:]]
