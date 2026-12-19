import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from task_1_tool_registry.tool_registry import (
    calculate,
    execute_tool,
    get_tool_schemas,
    search_company,
    get_weather,
)


def test_search_existing_company():
    result = search_company("Zoho")
    assert result["employees"] == 18000
    assert result["industry"] == "Technology"


def test_search_unknown_company():
    result = search_company("Unknown")
    assert result["status"] == "Company not found"


def test_get_weather():
    result = get_weather("Hyderabad")
    assert result["city"] == "Hyderabad"
    assert result["condition"] == "Sunny"


def test_calculate_addition():
    assert calculate("10 + 5") == 15


def test_calculate_multiplication():
    assert calculate("10 * 5") == 50


def test_calculate_rejects_unsafe_expression():
    result = calculate("__import__('os').system('echo hello')")
    assert result.startswith("Calculation error:")


def test_calculate_rejects_large_exponent():
    result = calculate("2 ** 101")
    assert result.startswith("Calculation error:")


def test_unknown_tool():
    result = execute_tool("unknown_tool", {})
    assert "unknown tool" in result


def test_arguments_must_be_dictionary():
    result = execute_tool("search_company", "Zoho")
    assert result == "Error: arguments must be a dictionary"


def test_missing_required_arguments():
    result = execute_tool("search_company", {})
    assert "missing required arguments" in result


def test_unexpected_arguments():
    result = execute_tool(
        "search_company",
        {"name": "Zoho", "age": 25}
    )
    assert "unexpected arguments" in result


def test_email_requires_approval():
    result = execute_tool(
        "send_email",
        {"to": "test@example.com", "body": "Hello"}
    )
    assert result == "Approval required before executing this tool"


def test_email_with_approval():
    result = execute_tool(
        "send_email",
        {"to": "test@example.com", "body": "Hello"},
        approved=True
    )
    assert result["status"] == "Email sent successfully (mock)"


def test_get_tool_schemas():
    schemas = get_tool_schemas()
    assert len(schemas) == 4