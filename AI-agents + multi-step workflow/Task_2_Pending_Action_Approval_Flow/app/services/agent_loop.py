
import uuid

from sqlalchemy.orm import Session

from app.services.approval_service import create_pending_action


def start_agent_run(
    db: Session,
    task: str,
    email_to: str = "a@x.com"
):
    """
    Start the agent and identify the tool required
    for the user's task.
    """

    run_id = str(uuid.uuid4())

    print(f"Agent started: {task}")

    # Simple task recognition for this assignment
    if "send email" in task.lower():

        print("Agent selected tool: send_email")

        action = create_pending_action(
            db=db,
            run_id=run_id,
            tool_name="send_email",
            args={"to": email_to}
        )

        print("Action status: PENDING")
        print("Agent paused. Waiting for reviewer approval.")

        return {
            "run_id": run_id,
            "action_id": action.id,
            "tool": action.tool,
            "status": action.status,
            "agent_state": "PAUSED",
            "message": "Agent is waiting for approval."
        }

    return {
        "run_id": run_id,
        "status": "COMPLETED",
        "agent_state": "COMPLETED",
        "message": "No approval-required tool was needed."
    }


def resume_agent(action):
    """
    Resume the agent after the reviewer makes a decision.
    """

    if action.status == "EXECUTED":

        return {
            "agent_state": "RESUMED",
            "message": "Email sent successfully. Agent run continues."
        }

    if action.status == "REJECTED":

        return {
            "agent_state": "RESUMED",
            "message": "Email not sent (rejected by reviewer)"
        }

    return {
        "agent_state": "PAUSED",
        "message": "Waiting for reviewer decision."
    }
