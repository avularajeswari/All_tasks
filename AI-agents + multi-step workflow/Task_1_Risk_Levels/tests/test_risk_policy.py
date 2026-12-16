
import pytest

import executor.execute_tool as executor
from tools.tool_registry import TOOL_REGISTRY, RiskLevel
from security.risk_policy import check_permission


def test_all_tools_have_risk_levels():
    """Every registered tool must have a risk level."""

    assert len(TOOL_REGISTRY) == 8

    for tool in TOOL_REGISTRY.values():
        assert isinstance(tool["risk"], RiskLevel)


def test_read_tool_executes_automatically():

    result = executor.execute_tool("search_customer")

    assert result["status"] == "success"
    assert result["executed"] is True


def test_write_tool_executes_and_notifies():

    result = executor.execute_tool("update_phone")

    assert result["status"] == "success"
    assert result["executed"] is True
    assert "log" in result
    assert "notification" in result


def test_delete_send_tool_does_not_execute_without_approval(monkeypatch):
    """Prove that execution never happens without approval."""

    execution_calls = []

    def fake_execution(tool_name):
        execution_calls.append(tool_name)
        return "Executed"

    monkeypatch.setattr(executor, "_run_tool", fake_execution)

    dangerous_tools = [
        "delete_customer",
        "send_email",
        "refund_payment"
    ]

    for tool_name in dangerous_tools:

        result = executor.execute_tool(
            tool_name,
            approved=False
        )

        assert result["status"] == "blocked"
        assert result["executed"] is False

    # No dangerous tool was executed
    assert execution_calls == []


def test_delete_send_tool_executes_after_approval(monkeypatch):

    execution_calls = []

    def fake_execution(tool_name):
        execution_calls.append(tool_name)
        return "Approved execution"

    monkeypatch.setattr(executor, "_run_tool", fake_execution)

    result = executor.execute_tool(
        "delete_customer",
        approved=True
    )

    assert result["status"] == "success"
    assert result["executed"] is True
    assert execution_calls == ["delete_customer"]


def test_unknown_tool_is_rejected():

    with pytest.raises(ValueError):
        executor.execute_tool("unknown_tool")


def test_delete_send_permission_requires_approval():

    assert check_permission(RiskLevel.DELETE_SEND, approved=False) is False

    assert check_permission(RiskLevel.DELETE_SEND, approved=True) is True
