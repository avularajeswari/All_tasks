
def test_email_approval_flow(client, monkeypatch):

    execution_calls = []

    # Simulate email sending
    def fake_send_email(to):
        execution_calls.append(to)

        return {
            "status": "success",
            "message": f"Email sent successfully to {to}"
        }

    monkeypatch.setattr(
        "app.services.tool_executor.send_email",
        fake_send_email
    )

    # Step 1: Start agent task
    response = client.post(
        "/run-agent",
        json={
            "task": "send email to customer",
            "email_to": "a@x.com"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "PENDING"
    assert data["agent_state"] == "PAUSED"

    action_id = data["action_id"]

    # Step 2: Check pending action
    pending_response = client.get("/pending-actions")

    assert pending_response.status_code == 200
    assert len(pending_response.json()) == 1

    # Step 3: Approve action
    approve_response = client.post(
        f"/pending-actions/{action_id}/approve"
    )

    assert approve_response.status_code == 200

    result = approve_response.json()

    assert result["status"] == "EXECUTED"
    assert result["agent"]["agent_state"] == "RESUMED"

    # Step 4: Verify email was executed
    assert execution_calls == ["a@x.com"]

    assert result["result"]["status"] == "success"
