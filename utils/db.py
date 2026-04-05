"""
AI Job Analyzer — Database Layer
=================================
SQLite database operations for users, resumes, and analyses.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path

from config import DB_PATH, DATA_DIR


def _get_connection() -> sqlite3.Connection:
    """Get a database connection with row factory."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Create all tables if they don't exist."""
    conn = _get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    NOT NULL UNIQUE,
            email       TEXT    NOT NULL UNIQUE,
            password_hash TEXT  NOT NULL,
            created_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS resumes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            filename    TEXT,
            raw_text    TEXT,
            parsed_skills TEXT,          -- JSON array
            parsed_data TEXT,            -- JSON object
            created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS analyses (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            job_title       TEXT,
            job_description TEXT,
            match_score     REAL,
            matched_skills  TEXT,        -- JSON array
            missing_skills  TEXT,        -- JSON array
            suggestions     TEXT,        -- JSON array
            full_result     TEXT,        -- JSON object
            created_at      TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS generated_resumes (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            target_role TEXT,
            resume_text TEXT,
            resume_data TEXT,            -- JSON object
            created_at  TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
    """)

    conn.commit()
    conn.close()


# ── User Operations ───────────────────────────────────────────

def create_user(username: str, email: str, password_hash: str) -> int | None:
    """Create a new user. Returns user ID or None if duplicate."""
    conn = _get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()


def get_user_by_email(email: str) -> dict | None:
    """Fetch user by email."""
    conn = _get_connection()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_username(username: str) -> dict | None:
    """Fetch user by username."""
    conn = _get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ── Resume Operations ─────────────────────────────────────────

def save_resume(user_id: int, filename: str, raw_text: str,
                parsed_skills: list, parsed_data: dict) -> int:
    """Save a parsed resume."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO resumes (user_id, filename, raw_text, parsed_skills, parsed_data)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, filename, raw_text,
         json.dumps(parsed_skills), json.dumps(parsed_data)),
    )
    conn.commit()
    resume_id = cursor.lastrowid
    conn.close()
    return resume_id


def get_user_resumes(user_id: int) -> list[dict]:
    """Get all resumes for a user, newest first."""
    conn = _get_connection()
    rows = conn.execute(
        "SELECT * FROM resumes WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
    ).fetchall()
    conn.close()
    results = []
    for r in rows:
        d = dict(r)
        d["parsed_skills"] = json.loads(d["parsed_skills"]) if d["parsed_skills"] else []
        d["parsed_data"] = json.loads(d["parsed_data"]) if d["parsed_data"] else {}
        results.append(d)
    return results


def get_latest_resume(user_id: int) -> dict | None:
    """Get the most recent resume for a user."""
    resumes = get_user_resumes(user_id)
    return resumes[0] if resumes else None


# ── Analysis Operations ───────────────────────────────────────

def save_analysis(user_id: int, job_title: str, job_description: str,
                  match_score: float, matched_skills: list,
                  missing_skills: list, suggestions: list,
                  full_result: dict) -> int:
    """Save a job analysis."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO analyses
           (user_id, job_title, job_description, match_score,
            matched_skills, missing_skills, suggestions, full_result)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        (user_id, job_title, job_description, match_score,
         json.dumps(matched_skills), json.dumps(missing_skills),
         json.dumps(suggestions), json.dumps(full_result)),
    )
    conn.commit()
    analysis_id = cursor.lastrowid
    conn.close()
    return analysis_id


def get_user_analyses(user_id: int, limit: int = 20) -> list[dict]:
    """Get recent analyses for a user."""
    conn = _get_connection()
    rows = conn.execute(
        "SELECT * FROM analyses WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (user_id, limit),
    ).fetchall()
    conn.close()
    results = []
    for r in rows:
        d = dict(r)
        d["matched_skills"] = json.loads(d["matched_skills"]) if d["matched_skills"] else []
        d["missing_skills"] = json.loads(d["missing_skills"]) if d["missing_skills"] else []
        d["suggestions"] = json.loads(d["suggestions"]) if d["suggestions"] else []
        d["full_result"] = json.loads(d["full_result"]) if d["full_result"] else {}
        results.append(d)
    return results


# ── Generated Resume Operations ───────────────────────────────

def save_generated_resume(user_id: int, target_role: str,
                          resume_text: str, resume_data: dict) -> int:
    """Save an AI-generated resume."""
    conn = _get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO generated_resumes (user_id, target_role, resume_text, resume_data)
           VALUES (?, ?, ?, ?)""",
        (user_id, target_role, resume_text, json.dumps(resume_data)),
    )
    conn.commit()
    rid = cursor.lastrowid
    conn.close()
    return rid


def get_user_generated_resumes(user_id: int) -> list[dict]:
    """Get all generated resumes for a user."""
    conn = _get_connection()
    rows = conn.execute(
        "SELECT * FROM generated_resumes WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,),
    ).fetchall()
    conn.close()
    results = []
    for r in rows:
        d = dict(r)
        d["resume_data"] = json.loads(d["resume_data"]) if d["resume_data"] else {}
        results.append(d)
    return results


# ── Stats ─────────────────────────────────────────────────────

def get_user_stats(user_id: int) -> dict:
    """Get aggregate stats for a user."""
    conn = _get_connection()
    resume_count = conn.execute(
        "SELECT COUNT(*) as c FROM resumes WHERE user_id = ?", (user_id,)
    ).fetchone()["c"]
    analysis_count = conn.execute(
        "SELECT COUNT(*) as c FROM analyses WHERE user_id = ?", (user_id,)
    ).fetchone()["c"]
    avg_score = conn.execute(
        "SELECT AVG(match_score) as avg FROM analyses WHERE user_id = ?", (user_id,)
    ).fetchone()["avg"]
    gen_count = conn.execute(
        "SELECT COUNT(*) as c FROM generated_resumes WHERE user_id = ?", (user_id,)
    ).fetchone()["c"]
    conn.close()
    return {
        "resumes_uploaded": resume_count,
        "analyses_done": analysis_count,
        "avg_match_score": round(avg_score, 1) if avg_score else 0,
        "resumes_generated": gen_count,
    }
