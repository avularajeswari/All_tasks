
import sqlite3
import json
from pathlib import Path


# Reuse Task 1 database
DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "Task_1_Research_Step"
    / "research.db"
)


def get_connection():
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Research database not found: {DB_PATH}. "
            "Run Task 1 first."
        )

    return sqlite3.connect(DB_PATH)


def initialize_email_table():

    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS email_drafts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            company_name TEXT NOT NULL,
            contact_name TEXT,
            industry TEXT,
            subject TEXT NOT NULL,
            body TEXT NOT NULL,
            personalisation_points TEXT,
            status TEXT NOT NULL DEFAULT 'DRAFT',
            UNIQUE(run_id, company_name)
        )
    """)

    conn.commit()
    conn.close()


def load_research(run_id):

    conn = get_connection()
    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT company_name, research_notes, status
        FROM research
        WHERE run_id = ?
    """, (run_id,)).fetchall()

    conn.close()

    return {
        row["company_name"]: row["research_notes"]
        for row in rows
    }


def save_email(
    run_id,
    company,
    contact_name,
    industry,
    draft
):

    conn = get_connection()

    conn.execute("""
        INSERT OR REPLACE INTO email_drafts (
            run_id,
            company_name,
            contact_name,
            industry,
            subject,
            body,
            personalisation_points,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        run_id,
        company,
        contact_name,
        industry,
        draft.subject,
        draft.body,
        json.dumps(draft.personalisation_points),
        "DRAFT"
    ))

    conn.commit()
    conn.close()
