
# Tool risk classification

TOOL_REGISTRY = {
    "send_email": {
        "risk": "DELETE_SEND",
        "description": "Send an email to a customer"
    }
}


def get_tool(tool_name):
    return TOOL_REGISTRY.get(tool_name)
