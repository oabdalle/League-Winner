from fastapi.testclient import TestClient

from backend.main import app
from backend.services.player_service import get_all_players


client = TestClient(app)


def test_trade_endpoint_one_for_one(monkeypatch):
    monkeypatch.setattr(
        "backend.main.generate_trade_analysis",
        lambda result: "Mock trade analysis",
    )

    players = get_all_players()
    player_ids = [player.id for player in players]

    response = client.post(
        "/trade/analyze",
        json={
            "roster_player_ids": player_ids[:12],
            "outgoing_player_ids": [player_ids[0]],
            "incoming_player_ids": [player_ids[12]],
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["analysis"]["before"]) == 9
    assert len(data["analysis"]["after"]) == 9
    assert len(data["analysis"]["changes"]) == 9
    assert len(data["analysis"]["updated_roster_player_ids"]) == 12
    assert data["ai_analysis"] == "Mock trade analysis"


def test_trade_endpoint_rejects_invalid_trade():
    players = get_all_players()
    player_ids = [player.id for player in players]

    response = client.post(
        "/trade/analyze",
        json={
            "roster_player_ids": player_ids[:12],
            "outgoing_player_ids": [999999999],
            "incoming_player_ids": [player_ids[12]],
        },
    )

    assert response.status_code == 400
