
from fastapi.testclient import TestClient

from backend.main import app


client = TestClient(app)


def test_get_all_players():
    response = client.get("/players")

    assert response.status_code == 200

    players = response.json()

    assert isinstance(players, list)
    assert len(players) == 3

def test_get_player_by_id():
    response = client.get("/player/1")

    assert response.status_code == 200

    player = response.json()

    assert isinstance(player, dict)
    assert player["id"] == 1
    assert player["name"] == "Nikola Jokic"

def test_get_player_by_id_not_found():
    response = client.get("/player/1999")

    assert response.status_code == 404

    error_response = response.json()

    assert error_response["detail"] == "Player not found"

def test_get_player_by_invalid_id():
    response = client.get("/player/ABC")

    assert response.status_code == 422