from fastapi.testclient import TestClient

from backend.main import app
from backend.services.player_service import get_all_players
import pytest
from unittest.mock import Mock


client = TestClient(app)


def test_trade_endpoint_one_for_one(monkeypatch):
    monkeypatch.setattr(
        "backend.main.generate_trade_analysis",
        lambda result, *, dataset: "Mock trade analysis",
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


@pytest.fixture
def trade_payload():
    player_ids = [
        player.id for player in get_all_players()
    ]

    return {
        "roster_player_ids": player_ids[:12],
        "outgoing_player_ids": [player_ids[0]],
        "incoming_player_ids": [player_ids[12]],
    }


@pytest.fixture
def mock_trade_ai(monkeypatch):
    mock = Mock(return_value="Mock trade analysis")

    monkeypatch.setattr(
        "backend.main.generate_trade_analysis",
        mock,
    )

    return mock


def test_trade_endpoint_two_for_two(mock_trade_ai):
    player_ids = [
        player.id for player in get_all_players()
    ]

    response = client.post(
        "/trade/analyze",
        json={
            "roster_player_ids": player_ids[:12],
            "outgoing_player_ids": player_ids[:2],
            "incoming_player_ids": player_ids[12:14],
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["analysis"]["updated_roster_player_ids"] == (
        player_ids[2:12] + player_ids[12:14]
    )

    assert data["ai_analysis"] == "Mock trade analysis"

    mock_trade_ai.assert_called_once()


@pytest.mark.parametrize(
    "field",
    [
        "roster_player_ids",
        "outgoing_player_ids",
        "incoming_player_ids",
    ],
)
def test_trade_endpoint_missing_required_field(
    trade_payload, mock_trade_ai, field
):
    del trade_payload[field]

    response = client.post(
        "/trade/analyze",
        json=trade_payload,
    )

    assert response.status_code == 422

    mock_trade_ai.assert_not_called()


@pytest.mark.parametrize(
    "field",
    [
        "roster_player_ids",
        "outgoing_player_ids",
        "incoming_player_ids",
    ],
)
def test_trade_endpoint_empty_player_list(
    trade_payload, mock_trade_ai, field
):
    trade_payload[field] = []

    response = client.post(
        "/trade/analyze",
        json=trade_payload,
    )

    assert response.status_code == 422

    mock_trade_ai.assert_not_called()


@pytest.mark.parametrize(
    "field",
    [
        "roster_player_ids",
        "outgoing_player_ids",
        "incoming_player_ids",
    ],
)
def test_trade_endpoint_duplicate_players(
    trade_payload, mock_trade_ai, field
):
    trade_payload[field].append(trade_payload[field][0])

    response = client.post(
        "/trade/analyze",
        json=trade_payload,
    )

    assert response.status_code == 422

    mock_trade_ai.assert_not_called()


def test_trade_endpoint_invalid_player_id(
    trade_payload, mock_trade_ai
):
    trade_payload["incoming_player_ids"] = ["ABC"]

    response = client.post(
        "/trade/analyze",
        json=trade_payload,
    )

    assert response.status_code == 422

    mock_trade_ai.assert_not_called()


def test_trade_endpoint_roster_too_small(
    trade_payload, mock_trade_ai
):
    trade_payload["roster_player_ids"] = (
        trade_payload["roster_player_ids"][:11]
    )

    response = client.post(
        "/trade/analyze",
        json=trade_payload,
    )

    assert response.status_code == 422

    mock_trade_ai.assert_not_called()


def test_trade_endpoint_roster_too_large(mock_trade_ai):
    player_ids = [
        player.id for player in get_all_players()
    ]

    response = client.post(
        "/trade/analyze",
        json={
            "roster_player_ids": player_ids[:16],
            "outgoing_player_ids": [player_ids[0]],
            "incoming_player_ids": [player_ids[16]],
        },
    )

    assert response.status_code == 422

    mock_trade_ai.assert_not_called()


def test_trade_endpoint_incoming_player_already_rostered(
    trade_payload, mock_trade_ai
):
    trade_payload["incoming_player_ids"] = [
        trade_payload["roster_player_ids"][1]
    ]

    response = client.post(
        "/trade/analyze",
        json=trade_payload,
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Incoming players cannot already be on your roster."
    )

    mock_trade_ai.assert_not_called()


def test_trade_endpoint_invalid_updated_roster_size(
    trade_payload, mock_trade_ai
):
    trade_payload["outgoing_player_ids"] = (
        trade_payload["roster_player_ids"][:2]
    )

    response = client.post(
        "/trade/analyze",
        json=trade_payload,
    )

    assert response.status_code == 400

    mock_trade_ai.assert_not_called()


def test_trade_endpoint_unexpected_service_error(
    trade_payload, mock_trade_ai, monkeypatch
):
    mock_calculate_trade = Mock(
        side_effect=RuntimeError("Unexpected failure")
    )

    monkeypatch.setattr(
        "backend.main.calculate_trade",
        mock_calculate_trade,
    )

    response = client.post(
        "/trade/analyze",
        json=trade_payload,
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "An unexpected error occurred while analyzing the trade."
    )

    mock_trade_ai.assert_not_called()


def test_trade_endpoint_ai_failure(
    trade_payload, mock_trade_ai
):
    mock_trade_ai.side_effect = RuntimeError(
        "Ollama unavailable"
    )

    response = client.post(
        "/trade/analyze",
        json=trade_payload,
    )

    assert response.status_code == 500

    mock_trade_ai.assert_called_once()

