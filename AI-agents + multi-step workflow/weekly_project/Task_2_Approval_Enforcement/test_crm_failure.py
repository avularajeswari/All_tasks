
import uuid

from weekly_project.Task_2_Approval_Enforcement.storage import (
    initialize_database,
    create_job,
    approve_job
)
from weekly_project.Task_2_Approval_Enforcement.workflow import process_email
from weekly_project.Task_2_Approval_Enforcement.mock_crm import MockCRM


def test_crm_failure_does_not_mark_email_as_logged():

    initialize_database()

    draft_id = f"crm_{uuid.uuid4().hex}"
    email = "john@company.com"

    # Create and approve the email
    create_job(draft_id, email)
    approve_job(draft_id)

    # Process the approved email
    result = process_email(draft_id)

    assert result is True

    # Simulate CRM being unavailable
    crm = MockCRM(is_available=False)

    crm_result = crm.log_email(draft_id, email)

    # CRM logging must fail
    assert crm_result is False

    # Email must not be recorded as logged in CRM
    assert len(crm.logged_emails) == 0

    print("PASS: CRM failure did not mark the email as logged.")
