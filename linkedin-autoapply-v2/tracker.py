"""
tracker.py — Application Tracker
Logs all applications to SQLite (to avoid duplicates) and CSV (for review).
"""

import sqlite3
import csv
import os
from datetime import datetime
from config import LOG_DB, LOG_CSV


def init_db():
    """Initialize the SQLite database."""
    os.makedirs(os.path.dirname(LOG_DB), exist_ok=True)
    conn = sqlite3.connect(LOG_DB)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            job_id TEXT PRIMARY KEY,
            title TEXT,
            company TEXT,
            location TEXT,
            url TEXT,
            match_score INTEGER,
            match_reason TEXT,
            keywords TEXT,
            cv_path TEXT,
            cover_letter_path TEXT,
            status TEXT,
            applied_at TEXT
        )
    """)
    conn.commit()
    conn.close()


def already_applied(job_id: str) -> bool:
    """Check if we've already applied to this job."""
    conn = sqlite3.connect(LOG_DB)
    c = conn.cursor()
    c.execute("SELECT job_id FROM applications WHERE job_id = ?", (job_id,))
    result = c.fetchone()
    conn.close()
    return result is not None


def log_application(job: dict):
    """Save an application record to SQLite and CSV."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # SQLite
    conn = sqlite3.connect(LOG_DB)
    c = conn.cursor()
    c.execute("""
        INSERT OR REPLACE INTO applications
        (job_id, title, company, location, url, match_score, match_reason,
         keywords, cv_path, cover_letter_path, status, applied_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        job.get("job_id", ""),
        job.get("title", ""),
        job.get("company", ""),
        job.get("location", ""),
        job.get("url", ""),
        job.get("match_score", 0),
        job.get("match_reason", ""),
        ", ".join(job.get("keywords", [])),
        job.get("cv_path", ""),
        job.get("cover_letter_path", ""),
        job.get("status", "Unknown"),
        now
    ))
    conn.commit()
    conn.close()

    # CSV
    os.makedirs(os.path.dirname(LOG_CSV), exist_ok=True)
    file_exists = os.path.exists(LOG_CSV)
    with open(LOG_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "applied_at", "title", "company", "location",
            "match_score", "status", "url", "match_reason", "keywords"
        ])
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "applied_at": now,
            "title": job.get("title", ""),
            "company": job.get("company", ""),
            "location": job.get("location", ""),
            "match_score": job.get("match_score", 0),
            "status": job.get("status", "Unknown"),
            "url": job.get("url", ""),
            "match_reason": job.get("match_reason", ""),
            "keywords": ", ".join(job.get("keywords", []))
        })


def print_summary():
    """Print a summary of all applications so far."""
    conn = sqlite3.connect(LOG_DB)
    c = conn.cursor()
    c.execute("SELECT status, COUNT(*) FROM applications GROUP BY status")
    rows = c.fetchall()
    conn.close()

    print("\n📊 Application Summary:")
    print("─" * 30)
    for status, count in rows:
        print(f"  {status}: {count}")
    print(f"\n  Full log: {LOG_CSV}")
