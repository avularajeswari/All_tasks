
import sqlite3
from pathlib import Path
from datetime import datetime, timezone, timedelta

import pymupdf
from apscheduler.schedulers.blocking import BlockingScheduler

from ingestion import ingest_document
from vector_store import delete_document


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCUMENTS_DIR = PROJECT_ROOT / "documents"
DB_NAME = PROJECT_ROOT / "document_sync.db"


# Actual PDF filename: (allowed role, displayed source name)
DOCUMENT_ROLES = {
    "Employee Handbook.pdf": ("all", "Employee Handbook.pdf"),
    "policy.pdf": ("hr", "hr_policy.pdf")
}


def create_database():

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                filename TEXT PRIMARY KEY,
                last_synced_at TEXT
            )
        """)

    print("Database created successfully.")


def update_sync_time(filename):

    now = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(DB_NAME) as conn:

        conn.execute("""
            INSERT INTO documents (filename, last_synced_at)
            VALUES (?, ?)
            ON CONFLICT(filename)
            DO UPDATE SET last_synced_at = excluded.last_synced_at
        """, (filename, now))


def get_old_documents():

    with sqlite3.connect(DB_NAME) as conn:

        rows = conn.execute("""
            SELECT filename, last_synced_at
            FROM documents
        """).fetchall()

    now = datetime.now(timezone.utc)
    old_documents = []

    for filename, last_synced_at in rows:

        synced_time = datetime.fromisoformat(last_synced_at)

        if now - synced_time > timedelta(hours=24):
            old_documents.append(filename)

    return old_documents


def sync_document(filename):

    pdf_path = DOCUMENTS_DIR / filename

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    allowed_roles, source_name = DOCUMENT_ROLES[filename]

    print(f"\nRefreshing document: {filename}")

    extracted_pages = []

    with pymupdf.open(pdf_path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            page_text = page.get_text("text").strip()

            if page_text:
                extracted_pages.append(
                    (page_text, page_number)
                )

    if not extracted_pages:
        raise ValueError(
            f"No readable text found in {filename}. "
            "This PDF may require OCR."
        )

    # Remove old chunks before indexing the new content
    delete_document(filename)

    for page_text, page_number in extracted_pages:

        ingest_document(
            text=page_text,
            filename=filename,
            page=page_number,
            allowed_roles=allowed_roles,
            source_name=source_name
        )

    update_sync_time(filename)

    print(f"Successfully refreshed: {filename}")


def refresh_old_documents():

    print("\nChecking document freshness...")

    old_documents = get_old_documents()

    if not old_documents:
        print("No documents need refreshing.")
        return

    for filename in old_documents:

        try:
            sync_document(filename)

        except Exception as error:
            print(f"Failed to refresh {filename}: {error}")


def ingest_new_documents():

    for filename in DOCUMENT_ROLES:

        pdf_path = DOCUMENTS_DIR / filename

        if not pdf_path.exists():
            print(f"PDF not found: {pdf_path}")
            continue

        # Force initial re-indexing when starting this demo
        try:
            sync_document(filename)

        except Exception as error:
            print(f"Initial ingestion failed for {filename}: {error}")


if __name__ == "__main__":

    create_database()

    # Re-index both PDFs to apply the correct role metadata
    ingest_new_documents()

    scheduler = BlockingScheduler()

    scheduler.add_job(
        refresh_old_documents,
        trigger="interval",
        hours=1
    )

    print("\nDocument refresh scheduler started.")
    print("Checking for documents older than 24 hours...")

    refresh_old_documents()

    print("Scheduler is running. Press Ctrl+C to stop.")

    scheduler.start()
