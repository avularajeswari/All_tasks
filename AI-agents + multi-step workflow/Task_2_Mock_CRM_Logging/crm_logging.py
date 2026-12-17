
import sqlite3
from datetime import datetime, timezone

DB_NAME = "crm.db"
SENT_FILE = "sent_emails.txt"


# 1. Create CRM database table
def create_crm_table():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS crm_activities (
            prospect_id TEXT NOT NULL,
            email_subject TEXT NOT NULL,
            body TEXT NOT NULL,
            sent_at TEXT NOT NULL,
            run_id TEXT NOT NULL,
            UNIQUE(run_id, prospect_id)
        )
    """)

    conn.commit()
    conn.close()


# 2. Mock email sender
def mock_send_email(prospect_id, subject, body):
    email_content = f"""
Prospect: {prospect_id}
Subject: {subject}
Body: {body}
-----------------------------
"""

    with open(SENT_FILE, "a", encoding="utf-8") as file:
        file.write(email_content)

    print(f"Email sent to {prospect_id}")


# 3. Process approval and CRM logging
def process_email(email, decision):

    if decision == "rejected":
        print(f"Email rejected for {email['prospect_id']}")
        return

    if decision != "approved":
        raise ValueError("Decision must be approved or rejected")

    conn = sqlite3.connect(DB_NAME)

    try:
        sent_at = datetime.now(timezone.utc).isoformat()

        cursor = conn.execute("""
            INSERT OR IGNORE INTO crm_activities
            (prospect_id, email_subject, body, sent_at, run_id)
            VALUES (?, ?, ?, ?, ?)
        """, (
            email["prospect_id"],
            email["subject"],
            email["body"],
            sent_at,
            email["run_id"]
        ))

        # Send only if a new CRM row was inserted
        if cursor.rowcount == 1:
            mock_send_email(
                email["prospect_id"],
                email["subject"],
                email["body"]
            )
            print("CRM activity logged successfully")

        else:
            print("Duplicate approval detected. Email not sent again.")

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# 4. View CRM records
def view_crm_records():
    conn = sqlite3.connect(DB_NAME)

    rows = conn.execute("""
        SELECT prospect_id, email_subject, body, sent_at, run_id
        FROM crm_activities
    """).fetchall()

    print("\nCRM ACTIVITY RECORDS")

    for row in rows:
        print(row)

    conn.close()


# 5. Run example
if __name__ == "__main__":

    create_crm_table()

    emails = [
        {
            "prospect_id": "P001",
            "subject": "Introduction",
            "body": "Hello, let's discuss our services.",
            "run_id": "RUN001"
        },
        {
            "prospect_id": "P002",
            "subject": "Product Demo",
            "body": "Would you like a product demo?",
            "run_id": "RUN002"
        },
        {
            "prospect_id": "P003",
            "subject": "Follow Up",
            "body": "Thank you for your interest.",
            "run_id": "RUN003"
        },
        {
            "prospect_id": "P004",
            "subject": "Special Offer",
            "body": "Check our special offer.",
            "run_id": "RUN004"
        },
        {
            "prospect_id": "P005",
            "subject": "Meeting Request",
            "body": "Can we schedule a meeting?",
            "run_id": "RUN005"
        }
    ]

    # Three approved emails
    process_email(emails[0], "approved")
    process_email(emails[1], "approved")

    # Edited email: update body before approval
    emails[2]["body"] = "Hello! Here is the revised follow-up message."
    process_email(emails[2], "approved")

    # One rejected email
    process_email(emails[3], "rejected")

    # Test idempotency: approve the first email again
    process_email(emails[0], "approved")

    view_crm_records()
