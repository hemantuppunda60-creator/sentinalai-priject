import sqlite3
import os

DB_FILE = "backend/company.db"

def get_conn():
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    return sqlite3.connect(DB_FILE, check_same_thread=False)
