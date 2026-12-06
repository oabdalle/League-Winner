
from concurrent.futures import ThreadPoolExecutor
import json
from unittest.mock import Mock

from fastapi.testclient import TestClient

from backend.main import app
from backend.services import analytics_service, player_service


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


def test_dataset_and_analytics_refresh_after_file_replacement(tmp_path, monkeypatch):
    path = tmp_path / "players.json"
    template = player_service.get_all_players()[0]
    records = [
        template.model_copy(update={"id": 1, "points": 20.0}),
        template.model_copy(update={"id": 2, "points": 10.0}),
    ]
    path.write_text(json.dumps([player.model_dump() for player in records]), encoding="utf-8")
    monkeypatch.setattr(player_service, "DATA_FILE", path)
    load = Mock(wraps=json.load)
    monkeypatch.setattr(player_service.json, "load", load)

    with ThreadPoolExecutor(max_workers=4) as pool:
        datasets = list(pool.map(lambda _: player_service.get_player_dataset(), range(4)))

    original = datasets[0]
    assert all(dataset is original for dataset in datasets)
    load.assert_called_once()

    players = original.get_all_players()
    player = players[-1]
    ranks = analytics_service.get_player_category_ranks(player.id, dataset=original)
    scores = analytics_service.get_dataset_player_scores([player.id], dataset=original)
    assert ranks["points"] == 2
    player.points = 30.0
    scores[player.id]["points"] = 0.0
    assert original.get_player_by_id(player.id).points != player.points
    assert analytics_service.get_dataset_player_scores([player.id], dataset=original) != scores

    updated_path = tmp_path / "replacement.json"
    updated_path.write_text(
        json.dumps([record.model_dump() for record in players]), encoding="utf-8"
    )
    updated_path.replace(path)

    assert analytics_service.get_category_rank(player.id, "points") == 1
    assert analytics_service.get_player_category_ranks(player.id, dataset=original) == ranks
    assert analytics_service.get_dataset_player_scores(
        [player.id], dataset=player_service.get_player_dataset()
    )[player.id]["points"] > 0
    assert load.call_count == 2
