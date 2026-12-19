
class MockCRM:

    def __init__(self, is_available=True):
        self.is_available = is_available
        self.logged_emails = []

    def log_email(self, draft_id, email):

        if not self.is_available:
            print("CRM is DOWN. Email was not logged.")
            return False

        self.logged_emails.append({
            "draft_id": draft_id,
            "email": email
        })

        print("Email successfully logged in CRM.")
        return True
