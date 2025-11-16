import pytest
from fastapi import status


@pytest.fixture
def team_with_users(client):
    team_data = {
        "team_name": "backend",
        "members": [
            {"user_id": "u1", "username": "Alice", "is_active": True},
            {"user_id": "u2", "username": "Bob", "is_active": True},
            {"user_id": "u3", "username": "Charlie", "is_active": True},
        ],
    }
    client.post("/team/add", json=team_data)
    return team_data


def test_create_pr(team_with_users, client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1",
    }
    response = client.post("/pullRequest/create", json=pr_data)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["pr"]["pull_request_id"] == "pr-1"
    assert data["pr"]["pull_request_name"] == "Add feature"
    assert data["pr"]["author_id"] == "u1"
    assert data["pr"]["status"] == "OPEN"
    assert len(data["pr"]["assigned_reviewers"]) <= 2
    assert "u1" not in data["pr"]["assigned_reviewers"]


def test_create_duplicate_pr(team_with_users, client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1",
    }
    response = client.post("/pullRequest/create", json=pr_data)
    assert response.status_code == status.HTTP_201_CREATED

    response = client.post("/pullRequest/create", json=pr_data)
    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.json()["detail"]["error"]["code"] == "PR_EXISTS"


def test_create_pr_nonexistent_author(client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "nonexistent",
    }
    response = client.post("/pullRequest/create", json=pr_data)
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"]["error"]["code"] == "NOT_FOUND"


def test_merge_pr(team_with_users, client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1",
    }
    client.post("/pullRequest/create", json=pr_data)

    response = client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["pr"]["status"] == "MERGED"
    assert data["pr"]["mergedAt"] is not None


def test_merge_pr_idempotent(team_with_users, client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1",
    }
    client.post("/pullRequest/create", json=pr_data)

    response1 = client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})
    assert response1.status_code == status.HTTP_200_OK

    response2 = client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})
    assert response2.status_code == status.HTTP_200_OK
    assert response2.json()["pr"]["status"] == "MERGED"


def test_merge_nonexistent_pr(client):
    response = client.post(
        "/pullRequest/merge", json={"pull_request_id": "nonexistent"}
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"]["error"]["code"] == "NOT_FOUND"


def test_reassign_reviewer(team_with_users, client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1",
    }
    create_response = client.post("/pullRequest/create", json=pr_data)
    assert create_response.status_code == status.HTTP_201_CREATED

    reviewers = create_response.json()["pr"]["assigned_reviewers"]
    if len(reviewers) > 0:
        old_reviewer = reviewers[0]

        response = client.post(
            "/pullRequest/reassign",
            json={"pull_request_id": "pr-1", "old_user_id": old_reviewer},
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "replaced_by" in data
        assert data["replaced_by"] != old_reviewer
        assert data["replaced_by"] in data["pr"]["assigned_reviewers"]


def test_reassign_reviewer_merged_pr(team_with_users, client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1",
    }
    create_response = client.post("/pullRequest/create", json=pr_data)
    assert create_response.status_code == status.HTTP_201_CREATED

    client.post("/pullRequest/merge", json={"pull_request_id": "pr-1"})

    reviewers = create_response.json()["pr"]["assigned_reviewers"]
    if len(reviewers) > 0:
        old_reviewer = reviewers[0]
        response = client.post(
            "/pullRequest/reassign",
            json={"pull_request_id": "pr-1", "old_user_id": old_reviewer},
        )
        assert response.status_code == status.HTTP_409_CONFLICT
        assert response.json()["detail"]["error"]["code"] == "PR_MERGED"


def test_reassign_nonexistent_reviewer(team_with_users, client):
    pr_data = {
        "pull_request_id": "pr-1",
        "pull_request_name": "Add feature",
        "author_id": "u1",
    }
    client.post("/pullRequest/create", json=pr_data)

    response = client.post(
        "/pullRequest/reassign",
        json={"pull_request_id": "pr-1", "old_user_id": "nonexistent"},
    )
    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.json()["detail"]["error"]["code"] == "NOT_ASSIGNED"
