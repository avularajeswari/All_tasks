
from app.tools.tool_registry import get_tool
from app.tools.email_tool import send_email


def execute_tool(tool_name: str, args: dict, approved: bool = False):
    """
    Execute a tool only when its risk policy allows it.
    """

    tool = get_tool(tool_name)

    if tool is None:
        raise ValueError(f"Unknown tool: {tool_name}")

    # DELETE_SEND requires explicit approval
    if tool["risk"] == "DELETE_SEND" and not approved:
        raise PermissionError(
            f"{tool_name} cannot execute without approval"
        )

    if tool_name == "send_email":
        return send_email(**args)

    raise ValueError(f"No executor available for: {tool_name}")
