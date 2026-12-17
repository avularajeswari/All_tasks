
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


# Connect to the existing Task 1 and Task 2 database
DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "Task_1_Research_Step"
    / "research.db"
)


# Database connection
def get_connection():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}. "
            "Run Task 1 and Task 2 first."
        )

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


# Create approval decisions table
def initialize_database():

    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS approval_decisions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            draft_id INTEGER NOT NULL,
            run_id TEXT NOT NULL,
            company_name TEXT NOT NULL,
            reviewer TEXT NOT NULL,
            decision TEXT NOT NULL,
            decision_time TEXT NOT NULL,
            reason TEXT
        )
    """)

    conn.commit()
    conn.close()


# Get all pending email drafts
def get_drafts():

    conn = get_connection()

    drafts = conn.execute("""
        SELECT
            e.id,
            e.run_id,
            e.company_name,
            e.contact_name,
            e.industry,
            e.subject,
            e.body,
            e.status,
            r.research_notes

        FROM email_drafts e

        LEFT JOIN research r
            ON e.run_id = r.run_id
            AND e.company_name = r.company_name

        WHERE e.status = 'DRAFT'

        ORDER BY e.id
    """).fetchall()

    conn.close()

    return drafts


# Get one email draft
def get_draft(draft_id):

    conn = get_connection()

    draft = conn.execute("""
        SELECT
            e.*,
            r.research_notes

        FROM email_drafts e

        LEFT JOIN research r
            ON e.run_id = r.run_id
            AND e.company_name = r.company_name

        WHERE e.id = ?
    """, (draft_id,)).fetchone()

    conn.close()

    return draft


# Save approval, edit and approval, or rejection
def save_decision(
    draft_id,
    reviewer,
    decision,
    reason="",
    subject=None,
    body=None
):

    conn = get_connection()

    try:

        conn.execute("BEGIN IMMEDIATE")

        draft = conn.execute("""
            SELECT *
            FROM email_drafts
            WHERE id = ?
        """, (draft_id,)).fetchone()

        if draft is None:
            raise ValueError("Draft not found.")

        if draft["status"] != "DRAFT":
            raise ValueError(
                "Only DRAFT emails can be reviewed."
            )

        if not reviewer.strip():
            raise ValueError("Reviewer name is required.")

        if decision == "APPROVED":

            conn.execute("""
                UPDATE email_drafts
                SET status = 'APPROVED'
                WHERE id = ? AND status = 'DRAFT'
            """, (draft_id,))

        elif decision == "EDIT_AND_APPROVE":

            if not subject or not body:
                raise ValueError(
                    "Subject and body are required."
                )

            conn.execute("""
                UPDATE email_drafts
                SET
                    subject = ?,
                    body = ?,
                    status = 'APPROVED'
                WHERE id = ? AND status = 'DRAFT'
            """, (subject, body, draft_id))

        elif decision == "REJECTED":

            if not reason.strip():
                raise ValueError(
                    "Rejection reason is required."
                )

            conn.execute("""
                UPDATE email_drafts
                SET status = 'REJECTED'
                WHERE id = ? AND status = 'DRAFT'
            """, (draft_id,))

        else:
            raise ValueError("Invalid decision.")

        # Record every decision in the audit table
        conn.execute("""
            INSERT INTO approval_decisions (
                draft_id,
                run_id,
                company_name,
                reviewer,
                decision,
                decision_time,
                reason
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            draft_id,
            draft["run_id"],
            draft["company_name"],
            reviewer,
            decision,
            datetime.now(timezone.utc).isoformat(),
            reason
        ))

        conn.commit()

    except Exception:

        conn.rollback()
        raise

    finally:

        conn.close()


# Get approval and rejection history
def get_decision_history():

    conn = get_connection()

    decisions = conn.execute("""
        SELECT
            draft_id,
            company_name,
            reviewer,
            decision,
            decision_time,
            reason

        FROM approval_decisions

        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return decisions


# Allow SENT status only after approval
def mark_as_sent(draft_id):

    conn = get_connection()

    try:

        cursor = conn.execute("""
            UPDATE email_drafts

            SET status = 'SENT'

            WHERE id = ?
            AND status = 'APPROVED'
        """, (draft_id,))

        conn.commit()

        updated = cursor.rowcount

        if updated == 0:
            raise ValueError(
                "Cannot send email. Approval is required first."
            )

        return True

    finally:

        conn.close()
