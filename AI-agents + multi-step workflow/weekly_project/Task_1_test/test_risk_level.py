
import sys
from pathlib import Path

import pytest

# Locate the existing Risk Levels project
PROJECT_ROOT = (
    Path(__file__).resolve().parents[1]
    / "Task_1_Risk_Levels"
)

sys.path.insert(0, str(PROJECT_ROOT))

from security.risk_policy import check_permission
from tools.tool_registry import RiskLevel


# Test 1: READ permission is allowed
def test_read_permission():
    result = check_permission(RiskLevel.READ)
    assert result is True


# Test 2: WRITE permission is allowed
def test_write_permission():
    result = check_permission(RiskLevel.WRITE)
    assert result is True


# Test 3: DELETE_SEND without approval is blocked
def test_delete_send_without_approval():
    result = check_permission(
        RiskLevel.DELETE_SEND,
        approved=False
    )
    assert result is False


# Test 4: DELETE_SEND with approval is allowed
def test_delete_send_with_approval():
    result = check_permission(
        RiskLevel.DELETE_SEND,
        approved=True
    )
    assert result is True


# Test 5: Unknown risk level is blocked
def test_unknown_risk_level():
    result = check_permission("UNKNOWN")
    assert result is False
