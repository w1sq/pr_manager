import pytest
from fastapi import status


@pytest.fixture
def team_with_users(client):
    team_data = {
        "team_name": "backend",
        "members": [
            {"user_id": "u1", "username": "Alice", "is_active": True},
            {"user_id": "u2", "username": "Bob", "is_active": True},
        ],
    }
    client.post("/team/add", json=team_data)
    return team_data


def test_set_user_active(team_with_users, client):
    response = client.post(
        "/users/setIsActive", json={"user_id": "u1", "is_active": False}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["user"]["user_id"] == "u1"
    assert data["user"]["is_active"] == False

    response = client.post(
        "/users/setIsActive", json={"user_id": "u1", "is_active": True}
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.json()["user"]["is_active"] == True


def test_set_user_active_nonexistent(client):
    response = client.post(
        "/users/setIsActive", json={"user_id": "nonexistent", "is_active": False}
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"]["error"]["code"] == "NOT_FOUND"


def test_get_review_empty(team_with_users, client):
    response = client.get("/users/getReview?user_id=u1")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["user_id"] == "u1"
    assert len(data["pull_requests"]) == 0


def test_get_review_with_prs(team_with_users, client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Test PR",
        "author_id": "u1",
    }
    client.post("/pullRequest/create", json=pr_data)

    response = client.get("/users/getReview?user_id=u2")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["user_id"] == "u2"
    assert "pull_requests" in data


def test_get_review_nonexistent_user(client):
    response = client.get("/users/getReview?user_id=nonexistent")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"]["error"]["code"] == "NOT_FOUND"
