
class ApprovalManager:

    def __init__(self):
        self.approvals = {}

    def create_draft(self, draft_id, email):
        self.approvals[draft_id] = {
            "email": email,
            "status": "pending"
        }
        print(f"Draft {draft_id} created. Approval pending.")

    def approve_draft(self, draft_id):
        if draft_id not in self.approvals:
            raise ValueError("Draft not found")

        self.approvals[draft_id]["status"] = "approved"
        print(f"Draft {draft_id} approved.")

    def is_approved(self, draft_id):
        if draft_id not in self.approvals:
            return False

        return self.approvals[draft_id]["status"] == "approved"
