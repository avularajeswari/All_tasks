
from tools.tool_registry import RiskLevel


def check_permission(risk, approved=False):

    if risk == RiskLevel.READ:
        return True

    elif risk == RiskLevel.WRITE:
        return True

    elif risk == RiskLevel.DELETE_SEND:
        return approved

    return False
