from fastapi import status


def test_create_team(client):
    team_data = {
        "team_name": "backend",
        "members": [
            {"user_id": "u1", "username": "Alice", "is_active": True},
            {"user_id": "u2", "username": "Bob", "is_active": True},
        ],
    }
    response = client.post("/team/add", json=team_data)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["team"]["team_name"] == "backend"
    assert len(data["team"]["members"]) == 2
    assert data["team"]["members"][0]["user_id"] == "u1"
    assert data["team"]["members"][1]["user_id"] == "u2"


def test_create_duplicate_team(client):
    team_data = {
        "team_name": "backend",
        "members": [
            {"user_id": "u1", "username": "Alice", "is_active": True},
        ],
    }
    response = client.post("/team/add", json=team_data)
    assert response.status_code == status.HTTP_201_CREATED

    response = client.post("/team/add", json=team_data)
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"]["error"]["code"] == "TEAM_EXISTS"


def test_get_team(client):
    team_data = {
        "team_name": "frontend",
        "members": [
            {"user_id": "u3", "username": "Charlie", "is_active": True},
        ],
    }
    client.post("/team/add", json=team_data)

    response = client.get("/team/get?team_name=frontend")
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["team_name"] == "frontend"
    assert len(data["members"]) == 1
    assert data["members"][0]["user_id"] == "u3"


def test_get_nonexistent_team(client):
    response = client.get("/team/get?team_name=nonexistent")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"]["error"]["code"] == "NOT_FOUND"


def test_create_team_updates_existing_users(client):
    team1_data = {
        "team_name": "team1",
        "members": [
            {"user_id": "u1", "username": "Alice", "is_active": True},
        ],
    }
    client.post("/team/add", json=team1_data)

    team2_data = {
        "team_name": "team2",
        "members": [
            {"user_id": "u1", "username": "Alice Updated", "is_active": False},
        ],
    }
    response = client.post("/team/add", json=team2_data)
    assert response.status_code == status.HTTP_201_CREATED

    response = client.get("/team/get?team_name=team2")
    assert response.status_code == status.HTTP_200_OK
    member = response.json()["members"][0]
    assert member["username"] == "Alice Updated"
    assert member["is_active"] == False
