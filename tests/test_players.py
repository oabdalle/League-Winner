
from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_get_all_players():
    response = client.get("/players")

    assert response.status_code == 200

    players = response.json()

    assert isinstance(players, list)
    assert len(players) == 569

def test_get_player_by_id():
    response = client.get("/player/1630639")

    assert response.status_code == 200

    player = response.json()

    assert isinstance(player, dict)
    assert player["id"] == 1630639
    assert player["name"] == "A.J. Lawson"

def test_get_player_by_id_not_found():
    players = client.get("/players").json()
    missing_id = max(player["id"] for player in players) + 1

    response = client.get(f"/player/{missing_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Player not found"

def test_get_player_by_invalid_id():
    response = client.get("/player/ABC")

    assert response.status_code == 422