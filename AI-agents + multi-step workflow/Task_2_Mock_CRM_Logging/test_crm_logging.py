
import unittest
import sqlite3
import os
import tempfile
from unittest.mock import patch

import crm_logging as crm


class TestCRMLogging(unittest.TestCase):

    def setUp(self):
        # Create a temporary folder for testing
        self.temp_dir = tempfile.TemporaryDirectory()

        # Use separate test database and email file
        self.db_path = os.path.join(
            self.temp_dir.name, "test_crm.db"
        )
        self.email_path = os.path.join(
            self.temp_dir.name, "test_emails.txt"
        )

        self.db_patch = patch.object(crm, "DB_NAME", self.db_path)
        self.file_patch = patch.object(crm, "SENT_FILE", self.email_path)

        self.db_patch.start()
        self.file_patch.start()

        crm.create_crm_table()

    def tearDown(self):
        self.db_patch.stop()
        self.file_patch.stop()
        self.temp_dir.cleanup()

    def make_email(self, prospect_id, run_id, body="Hello customer"):
        return {
            "prospect_id": prospect_id,
            "subject": "Test Email",
            "body": body,
            "run_id": run_id
        }

    def get_crm_rows(self):
        conn = sqlite3.connect(self.db_path)
        rows = conn.execute(
            "SELECT * FROM crm_activities"
        ).fetchall()
        conn.close()
        return rows

    # Test 1: Approved email
    def test_approved_email(self):
        email = self.make_email("P001", "RUN001")

        crm.process_email(email, "approved")

        self.assertEqual(len(self.get_crm_rows()), 1)
        self.assertTrue(os.path.exists(self.email_path))

    # Test 2: Rejected email
    def test_rejected_email(self):
        email = self.make_email("P002", "RUN002")

        crm.process_email(email, "rejected")

        self.assertEqual(len(self.get_crm_rows()), 0)
        self.assertFalse(os.path.exists(self.email_path))

    # Test 3: Edited email
    def test_edited_email(self):
        email = self.make_email(
            "P003",
            "RUN003",
            "Original message"
        )

        email["body"] = "Edited message"

        crm.process_email(email, "approved")

        rows = self.get_crm_rows()

        self.assertEqual(rows[0][2], "Edited message")

    # Test 4: Duplicate approval
    def test_duplicate_approval(self):
        email = self.make_email("P004", "RUN004")

        crm.process_email(email, "approved")
        crm.process_email(email, "approved")

        self.assertEqual(len(self.get_crm_rows()), 1)

        with open(self.email_path, encoding="utf-8") as file:
            content = file.read()

        self.assertEqual(content.count("Prospect:"), 1)

    # Test 5: Complete task scenario
    def test_complete_task_scenario(self):
        emails = [
            self.make_email("P001", "RUN001"),
            self.make_email("P002", "RUN002"),
            self.make_email("P003", "RUN003"),
            self.make_email("P004", "RUN004"),
        ]

        # Three approved emails
        crm.process_email(emails[0], "approved")
        crm.process_email(emails[1], "approved")

        emails[2]["body"] = "Edited follow-up message"
        crm.process_email(emails[2], "approved")

        # One rejected email
        crm.process_email(emails[3], "rejected")

        # Approve first email again
        crm.process_email(emails[0], "approved")

        rows = self.get_crm_rows()

        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[2][2], "Edited follow-up message")

        # Check run_id traceability
        run_ids = [row[4] for row in rows]
        self.assertEqual(run_ids, ["RUN001", "RUN002", "RUN003"])

        # Check exactly three mock emails
        with open(self.email_path, encoding="utf-8") as file:
            content = file.read()

        self.assertEqual(content.count("Prospect:"), 3)


if __name__ == "__main__":
    unittest.main()
