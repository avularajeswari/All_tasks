
from enum import Enum


class RiskLevel(Enum):
    READ = "READ"
    WRITE = "WRITE"
    DELETE_SEND = "DELETE_SEND"


# Every tool must have a risk level
TOOL_REGISTRY = {
    "search_customer": {
        "risk": RiskLevel.READ,
        "description": "Search customer information"
    },
    "update_phone": {
        "risk": RiskLevel.WRITE,
        "description": "Update customer phone number"
    },
    "delete_customer": {
        "risk": RiskLevel.DELETE_SEND,
        "description": "Delete customer information"
    },
    "send_email": {
        "risk": RiskLevel.DELETE_SEND,
        "description": "Send an email"
    },
    "read_invoice": {
        "risk": RiskLevel.READ,
        "description": "Read invoice details"
    },
    "create_ticket": {
        "risk": RiskLevel.WRITE,
        "description": "Create a support ticket"
    },
    "refund_payment": {
        "risk": RiskLevel.DELETE_SEND,
        "description": "Refund customer payment"
    },
    "export_report": {
        "risk": RiskLevel.READ,
        "description": "Export an existing report"
    }
}


def get_tool(tool_name):
    """Get tool details from registry."""
    return TOOL_REGISTRY.get(tool_name)
