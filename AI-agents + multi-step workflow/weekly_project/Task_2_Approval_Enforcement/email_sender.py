
class EmailSender:

    def __init__(self, approval_manager):
        self.approval_manager = approval_manager
        self.sent_emails = []

    def send_email(self, draft_id, email):

        # Check approval before sending
        if not self.approval_manager.is_approved(draft_id):
            print("403 Forbidden: Email not approved.")
            return False

        # Send email only after approval
        self.sent_emails.append({
            "draft_id": draft_id,
            "email": email
        })

        print(f"Email successfully sent to {email}")
        return True
