
def test_email_rejection_flow(client, monkeypatch):

    execution_calls = []

    # Track whether email execution happens
    def fake_send_email(to):
        execution_calls.append(to)

        return {
            "status": "success",
            "message": "Email sent"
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

    action_id = data["action_id"]

    # Step 2: Reject action
    reject_response = client.post(
        f"/pending-actions/{action_id}/reject"
    )

    assert reject_response.status_code == 200

    result = reject_response.json()

    assert result["status"] == "REJECTED"

    # Step 3: Check agent resumed
    assert result["agent"]["agent_state"] == "RESUMED"

    assert result["agent"]["message"] == (
        "Email not sent (rejected by reviewer)"
    )

    # Step 4: Prove email was never executed
    assert execution_calls == []
