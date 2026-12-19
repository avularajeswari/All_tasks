
import sqlite3
from weekly_project.Task_2_Approval_Enforcement.storage import DB_NAME, get_job


def process_email(draft_id):

    job = get_job(draft_id)

    if job is None:
        print("Draft not found.")
        return False

    if job["approved"] != 1:
        print("Email not approved. Sending blocked.")
        return False

    conn = sqlite3.connect(DB_NAME)

    try:
        conn.execute("BEGIN IMMEDIATE")

        # Check whether this draft was already sent
        existing = conn.execute(
            "SELECT draft_id FROM sent_emails WHERE draft_id = ?",
            (draft_id,)
        ).fetchone()

        if existing:
            print("Email already sent. Duplicate blocked.")
            conn.rollback()
            return False

        # Record mock delivery and sent status together
        conn.execute(
            "INSERT INTO sent_emails (draft_id) VALUES (?)",
            (draft_id,)
        )

        conn.execute(
            "UPDATE email_jobs SET sent = 1 WHERE draft_id = ?",
            (draft_id,)
        )

        conn.commit()

        print(f"Email sent successfully: {job['email']}")
        return True

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()
