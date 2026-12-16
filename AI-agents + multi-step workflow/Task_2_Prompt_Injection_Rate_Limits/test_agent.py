
import pytest
from fastapi.testclient import TestClient
import agent
from rate_limiter import app, r

client = TestClient(app)

def test_six_requests(monkeypatch):

    user_id = "test_user_001"

    # Mock the agent to avoid API calls
    monkeypatch.setattr(
        agent,
        "run_agent",
        lambda query: "Agent executed successfully"
    )

    # Clear previous test count
    r.delete(f"agent_limit:{user_id}")

    for i in range(1, 7):

        response = client.post(
            "/run-agent",
            params={"query": "Explain customer support."},
            headers={"x-user-id": user_id}
        )

        print(f"Request {i}: {response.status_code}")

        if i <= 5:
            assert response.status_code == 200
        else:
            assert response.status_code == 429

    print("Rate limit test passed!")

if __name__ == "__main__":
    test_six_requests()