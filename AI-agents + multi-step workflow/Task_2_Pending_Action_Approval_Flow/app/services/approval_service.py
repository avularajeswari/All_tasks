
import json

from sqlalchemy.orm import Session

from app.database.models import PendingAction
from app.services.tool_executor import execute_tool


def create_pending_action(
    db: Session,
    run_id: str,
    tool_name: str,
    args: dict
):
    """Save a tool request and wait for human approval."""

    action = PendingAction(
        run_id=run_id,
        tool=tool_name,
        args=json.dumps(args),
        status="PENDING"
    )

    db.add(action)
    db.commit()
    db.refresh(action)

    return action


def approve_action(db: Session, action_id: int):
    """Approve and execute a pending action."""

    action = db.query(PendingAction).filter(
        PendingAction.id == action_id
    ).with_for_update().first()

    if action is None:
        raise ValueError("Pending action not found")

    if action.status != "PENDING":
        raise ValueError("Action has already been decided")

    # Record approval before execution
    action.status = "APPROVED"
    db.commit()

    try:
        args = json.loads(action.args)

        # Execute only after approval
        result = execute_tool(action.tool, args, approved=True)
        action.result = json.dumps(result)
        action.status = "EXECUTED"

        db.commit()
        db.refresh(action)

        return action

    except Exception as error:
        db.rollback()

        action = db.query(PendingAction).filter(
            PendingAction.id == action_id
        ).first()

        action.status = "FAILED"
        action.result = str(error)

        db.commit()
        db.refresh(action)

        raise ValueError(f"Tool execution failed: {error}")


def reject_action(db: Session, action_id: int):
    """Reject an action without executing the tool."""

    action = db.query(PendingAction).filter(
        PendingAction.id == action_id
    ).first()

    if action is None:
        raise ValueError("Pending action not found")

    if action.status != "PENDING":
        raise ValueError("Action has already been decided")

    action.status = "REJECTED"
    action.result = "Email not sent (rejected by reviewer)"

    db.commit()
    db.refresh(action)

    return action
