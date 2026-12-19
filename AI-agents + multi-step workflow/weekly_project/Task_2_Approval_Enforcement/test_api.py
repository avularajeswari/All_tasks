
from fastapi.testclient import TestClient
from weekly_project.Task_2_Approval_Enforcement.api import app

client = TestClient(app)


def test_direct_api_send_without_approval():
    response = client.post(
        "/send",
        json={
            "draft_id": "draft_api_001",
            "email": "john@company.com"
        }
    )

    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Email sending requires approval"
    )
