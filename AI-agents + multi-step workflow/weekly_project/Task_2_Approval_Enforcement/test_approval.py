
from weekly_project.Task_2_Approval_Enforcement.approval_manager import ApprovalManager
from weekly_project.Task_2_Approval_Enforcement.email_sender import EmailSender


def test_unapproved_email_is_blocked():
    manager = ApprovalManager()
    sender = EmailSender(manager)

    manager.create_draft("draft_003", "john@company.com")

    result = sender.send_email(
        "draft_003",
        "john@company.com"
    )

    assert result is False
    assert len(sender.sent_emails) == 0


def test_approved_email_can_be_sent():
    manager = ApprovalManager()
    sender = EmailSender(manager)

    manager.create_draft("draft_004", "john@company.com")
    manager.approve_draft("draft_004")

    result = sender.send_email(
        "draft_004",
        "john@company.com"
    )

    assert result is True
    assert len(sender.sent_emails) == 1
