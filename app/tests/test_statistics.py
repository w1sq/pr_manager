def test_get_statistics_empty(client):
    response = client.get("/statistics")
    assert response.status_code == 200

    data = response.json()
    assert "overall" in data
    assert "by_user" in data
    assert "by_pr" in data

    overall = data["overall"]
    assert overall["total_prs"] == 0
    assert overall["open_prs"] == 0
    assert overall["merged_prs"] == 0
    assert overall["total_assignments"] == 0

    assert data["by_user"] == []
    assert data["by_pr"] == []


def test_get_statistics_with_data(client):
    team_response = client.post(
        "/team/add",
        json={
            "team_name": "Team1",
            "members": [
                {"user_id": "user1", "username": "User1", "is_active": True},
                {"user_id": "user2", "username": "User2", "is_active": True},
                {"user_id": "user3", "username": "User3", "is_active": True},
            ],
        },
    )
    assert team_response.status_code == 201

    pr_response = client.post(
        "/pullRequest/create",
        json={
            "pull_request_id": "pr1",
            "pull_request_name": "PR1",
            "author_id": "user1",
        },
    )
    assert pr_response.status_code == 201

    response = client.get("/statistics")
    assert response.status_code == 200

    data = response.json()
    overall = data["overall"]
    assert overall["total_prs"] == 1
    assert overall["open_prs"] == 1
    assert overall["merged_prs"] == 0
    assert overall["total_assignments"] >= 0

    if overall["total_assignments"] > 0:
        assert len(data["by_user"]) > 0
        for user_stat in data["by_user"]:
            assert "user_id" in user_stat
            assert "username" in user_stat
            assert "assignment_count" in user_stat
            assert user_stat["assignment_count"] > 0

    assert len(data["by_pr"]) >= 0
    if len(data["by_pr"]) > 0:
        for pr_stat in data["by_pr"]:
            assert "pull_request_id" in pr_stat
            assert "pull_request_name" in pr_stat
            assert "reviewer_count" in pr_stat


def test_get_statistics_after_merge(client):
    client.post(
        "/team/add",
        json={
            "team_name": "Team1",
            "members": [
                {"user_id": "user1", "username": "User1", "is_active": True},
                {"user_id": "user2", "username": "User2", "is_active": True},
            ],
        },
    )

    client.post(
        "/pullRequest/create",
        json={
            "pull_request_id": "pr1",
            "pull_request_name": "PR1",
            "author_id": "user1",
        },
    )

    client.post("/pullRequest/merge", json={"pull_request_id": "pr1"})

    response = client.get("/statistics")
    assert response.status_code == 200

    data = response.json()
    overall = data["overall"]
    assert overall["total_prs"] == 1
    assert overall["open_prs"] == 0
    assert overall["merged_prs"] == 1
