
import sqlite3

DB_NAME = "research.db"


def initialize_database():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS research (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            company_name TEXT NOT NULL,
            research_notes TEXT,
            source TEXT,
            status TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def save_research(run_id, company_name, result):
    conn = sqlite3.connect(DB_NAME)

    if result is None:
        notes = None
        source = None
        status = "no research"
    else:
        notes = result["notes"]
        source = result["source"]
        status = "researched"

    conn.execute("""
        INSERT INTO research
        (run_id, company_name, research_notes, source, status)
        VALUES (?, ?, ?, ?, ?)
    """, (run_id, company_name, notes, source, status))

    conn.commit()
    conn.close()
