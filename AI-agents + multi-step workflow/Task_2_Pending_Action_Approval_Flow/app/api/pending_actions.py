
import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.database.models import PendingAction
from app.services.approval_service import (
    approve_action,
    reject_action
)
from app.services.agent_loop import (
    start_agent_run,
    resume_agent
)


router = APIRouter()


# Request format for starting an agent task
class AgentTaskRequest(BaseModel):
    task: str
    email_to: str = "a@x.com"


# Start agent task and create pending action
@router.post("/run-agent")
def run_agent(
    request: AgentTaskRequest,
    db: Session = Depends(get_db)
):
    return start_agent_run(
        db=db,
        task=request.task,
        email_to=request.email_to
    )


# GET all pending actions
@router.get("/pending-actions")
def get_pending_actions(
    db: Session = Depends(get_db)
):
    actions = db.query(PendingAction).filter(
        PendingAction.status == "PENDING"
    ).all()

    return [
        {
            "id": action.id,
            "run_id": action.run_id,
            "tool": action.tool,
            "args": json.loads(action.args),
            "status": action.status,
            "created_at": action.created_at.isoformat(),
            "result": action.result
        }
        for action in actions
    ]


# APPROVE pending action
@router.post("/pending-actions/{action_id}/approve")
def approve_pending_action(
    action_id: int,
    db: Session = Depends(get_db)
):
    try:
        action = approve_action(db, action_id)

        # Resume agent after successful execution
        agent_response = resume_agent(action)

        return {
            "id": action.id,
            "status": action.status,
            "tool": action.tool,
            "result": json.loads(action.result),
            "agent": agent_response
        }

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


# REJECT pending action
@router.post("/pending-actions/{action_id}/reject")
def reject_pending_action(
    action_id: int,
    db: Session = Depends(get_db)
):
    try:
        action = reject_action(db, action_id)

        # Resume agent after rejection
        agent_response = resume_agent(action)

        return {
            "id": action.id,
            "status": action.status,
            "message": action.result,
            "agent": agent_response
        }

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )
