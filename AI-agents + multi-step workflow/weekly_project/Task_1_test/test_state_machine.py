import sys
from pathlib import Path
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "Task_2_Agent_Loop"))

from Task_2_Agent_Loop import agent_loop

# Test 1: Agent completes the Zoho task
def test_agent_completes_task(monkeypatch):

    def fake_execute_tool(tool_name, args):
        if tool_name == "search_company":
            return {"employees": 100}

        if tool_name == "calculate":
            return 15

    monkeypatch.setattr(
        agent_loop,
        "execute_tool",
        fake_execute_tool
    )

    result = agent_loop.run_agent(
        "Find the size of company Zoho and calculate 15%"
    )

    assert result == "15% of Zoho's employees is 15."


# Test 2: Agent stops when it receives a final answer
def test_agent_final_state(monkeypatch):

    def fake_llm(messages):
        return {
            "type": "final",
            "thought": "Task completed.",
            "answer": "Task successful."
        }

    monkeypatch.setattr(agent_loop, "llm", fake_llm)

    result = agent_loop.run_agent("Test task")

    assert result == "Task successful."


# Test 3: Agent stops safely for an invalid response
def test_agent_invalid_response(monkeypatch):

    def fake_llm(messages):
        return {
            "type": "unknown",
            "thought": "Invalid response."
        }

    monkeypatch.setattr(agent_loop, "llm", fake_llm)

    result = agent_loop.run_agent("Test task")

    assert result is None


# Test 4: Agent stops when terminal signal is received
def test_agent_terminal_signal(monkeypatch):

    def fake_llm(messages):
        return {
            "type": "action",
            "thought": "Execute tool.",
            "tool": "test_tool",
            "args": {}
        }

    def fake_execute_tool(tool_name, args):
        return {
            "terminal": True,
            "result": "Workflow completed"
        }

    monkeypatch.setattr(agent_loop, "llm", fake_llm)
    monkeypatch.setattr(
        agent_loop,
        "execute_tool",
        fake_execute_tool
    )

    result = agent_loop.run_agent("Test task")

    assert result == "Workflow completed"


# Test 5: Agent stops after maximum iterations
def test_agent_max_iterations(monkeypatch):

    call_count = 0

    def fake_llm(messages):
        nonlocal call_count
        call_count += 1

        return {
            "type": "action",
            "thought": "Continue processing.",
            "tool": "test_tool",
            "args": {}
        }

    def fake_execute_tool(tool_name, args):
        return {"status": "working"}

    monkeypatch.setattr(agent_loop, "llm", fake_llm)
    monkeypatch.setattr(
        agent_loop,
        "execute_tool",
        fake_execute_tool
    )

    result = agent_loop.run_agent("Test task")

    assert result is None
    assert call_count == agent_loop.MAX_ITERATIONS
    assert call_count == 8
