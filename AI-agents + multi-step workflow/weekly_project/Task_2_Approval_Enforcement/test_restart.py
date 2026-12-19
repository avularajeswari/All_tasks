
import uuid

from weekly_project.Task_2_Approval_Enforcement.storage import (
    initialize_database,
    create_job,
    approve_job,
    get_job
)
from weekly_project.Task_2_Approval_Enforcement.workflow import process_email


def test_restart_does_not_send_duplicate_email():

    initialize_database()

    # Generate a fresh ID for every test run
    draft_id = f"restart_{uuid.uuid4().hex}"
    email = "restart@example.com"

    create_job(draft_id, email)
    approve_job(draft_id)

    # First processing attempt
    first_result = process_email(draft_id)

    assert first_result is True
    assert get_job(draft_id)["sent"] == 1

    # Simulate restarting and processing the same job again
    second_result = process_email(draft_id)

    assert second_result is False
    assert get_job(draft_id)["sent"] == 1
