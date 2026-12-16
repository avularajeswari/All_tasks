
from tools.tool_registry import get_tool, RiskLevel
from security.risk_policy import check_permission


def _run_tool(tool_name):
    """Simulate execution of a registered tool."""
    print(f"EXECUTING: {tool_name}")
    return f"{tool_name} executed successfully"


def execute_tool(tool_name, approved=False):

    # Step 1: Check tool registration
    tool = get_tool(tool_name)

    if tool is None:
        raise ValueError(f"Unknown tool: {tool_name}")

    risk = tool["risk"]

    # Step 2: Enforce permission policy BEFORE execution
    if not check_permission(risk, approved):
        message = f"BLOCKED: {tool_name} requires approval."

        print(message)

        return {
            "status": "blocked",
            "tool": tool_name,
            "risk": risk.value,
            "executed": False,
            "message": message
        }

    # Step 3: Execute only after permission is granted
    result = _run_tool(tool_name)

    # Step 4: WRITE tools must log and notify
    if risk == RiskLevel.WRITE:

        log_message = f"LOG: {tool_name} executed"
        notification = f"NOTIFICATION: {tool_name} executed"

        print(log_message)
        print(notification)

        return {
            "status": "success",
            "tool": tool_name,
            "risk": risk.value,
            "executed": True,
            "result": result,
            "log": log_message,
            "notification": notification
        }

    return {
        "status": "success",
        "tool": tool_name,
        "risk": risk.value,
        "executed": True,
        "result": result
    }
