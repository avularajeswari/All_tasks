
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from weekly_project.Task_2_Approval_Enforcement.approval_manager import ApprovalManager
from weekly_project.Task_2_Approval_Enforcement.email_sender import EmailSender

app = FastAPI()

manager = ApprovalManager()
sender = EmailSender(manager)


class SendRequest(BaseModel):
    draft_id: str
    email: str


@app.post("/send")
def send_email(request: SendRequest):

    # Direct API approval check
    if not manager.is_approved(request.draft_id):
        raise HTTPException(
            status_code=403,
            detail="Email sending requires approval"
        )

    result = sender.send_email(
        request.draft_id,
        request.email
    )

    return {
        "message": "Email sent successfully",
        "success": result
    }
