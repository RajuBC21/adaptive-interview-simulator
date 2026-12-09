import os
import sqlite3
from backend.config import DB_PATH


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS sessions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seniority TEXT, job_description TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("""CREATE TABLE IF NOT EXISTS turns(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER, turn_no INTEGER,
            question TEXT, answer TEXT, score INTEGER,
            competency TEXT, feedback TEXT, difficulty TEXT)""")


def create_session(job_description, seniority) -> int:
    with get_conn() as c:
        cur = c.execute(
            "INSERT INTO sessions(seniority, job_description) VALUES (?, ?)",
            (seniority, job_description))
        return cur.lastrowid


def save_turn(session_id, turn_no, question, answer, score,
              competency, feedback, difficulty):
    with get_conn() as c:
        c.execute("""INSERT INTO turns(session_id, turn_no, question, answer,
                     score, competency, feedback, difficulty)
                     VALUES (?,?,?,?,?,?,?,?)""",
                  (session_id, turn_no, question, answer, score,
                   competency, feedback, difficulty))
