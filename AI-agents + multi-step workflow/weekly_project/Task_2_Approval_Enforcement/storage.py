
import sqlite3

DB_NAME = "approval_system.db"


def initialize_database():
    conn = sqlite3.connect(DB_NAME)

    # Store email drafts and approval status
    conn.execute("""
        CREATE TABLE IF NOT EXISTS email_jobs (
            draft_id TEXT PRIMARY KEY,
            email TEXT NOT NULL,
            approved INTEGER DEFAULT 0,
            sent INTEGER DEFAULT 0
        )
    """)

    # Store successfully processed mock email deliveries
    conn.execute("""
        CREATE TABLE IF NOT EXISTS sent_emails (
            draft_id TEXT PRIMARY KEY
        )
    """)

    conn.commit()
    conn.close()


def create_job(draft_id, email):
    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        """
        INSERT OR IGNORE INTO email_jobs
        (draft_id, email, approved, sent)
        VALUES (?, ?, 0, 0)
        """,
        (draft_id, email)
    )

    conn.commit()
    conn.close()


def approve_job(draft_id):
    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        """
        UPDATE email_jobs
        SET approved = 1
        WHERE draft_id = ?
        """,
        (draft_id,)
    )

    conn.commit()
    conn.close()


def get_job(draft_id):
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    job = conn.execute(
        """
        SELECT *
        FROM email_jobs
        WHERE draft_id = ?
        """,
        (draft_id,)
    ).fetchone()

    conn.close()

    return dict(job) if job else None


def mark_as_sent(draft_id):
    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        """
        UPDATE email_jobs
        SET sent = 1
        WHERE draft_id = ?
        AND approved = 1
        AND sent = 0
        """,
        (draft_id,)
    )

    conn.commit()
    conn.close()
