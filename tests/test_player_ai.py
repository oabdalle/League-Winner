import json
import pytest

from types import SimpleNamespace
from unittest.mock import Mock
from fastapi.testclient import TestClient

from backend.main import app
from backend.services import (
    ai_service,
    player_service,
    analytics_service,
    ollama_client,
)


client = TestClient(app)

EXPECTED_ANALYSIS = "Mocked fantasy basketball analysis."


@pytest.fixture
def players():
    return player_service.get_all_players()[:2]


@pytest.fixture
def missing_player_id():
    return max(
        player.id for player in player_service.get_all_players()
    ) + 1


@pytest.fixture
def mock_chat(monkeypatch):
    mock = Mock(
        return_value=SimpleNamespace(
            message=SimpleNamespace(
                content=EXPECTED_ANALYSIS
            )
        )
    )

    monkeypatch.setattr(ollama_client.Client, "chat", mock)

    return mock


def get_sent_prompt(mock_chat):
    return mock_chat.call_args.kwargs["messages"][-1]["content"]


def test_generate_response(mock_chat):
    result = ai_service.generate_response("Analyze this player.")

    assert result == EXPECTED_ANALYSIS

    mock_chat.assert_called_once()

    assert get_sent_prompt(mock_chat) == "Analyze this player."


def test_build_player_context(players):
    player = players[0]

    context = ai_service.build_player_context(player.id)

    assert json.loads(context) == player.model_dump()


def test_build_player_context_not_found(missing_player_id):
    result = ai_service.build_player_context(missing_player_id)

    assert result == "Player not found."


def test_individual_player_analysis(players, mock_chat):
    player = players[0]

    result = ai_service.analyze_player(player.id)

    assert result == EXPECTED_ANALYSIS

    mock_chat.assert_called_once()

    prompt = get_sent_prompt(mock_chat)

    assert player.model_dump_json() in prompt
    assert "2024-25" in prompt
    assert "Fantasy Basketball Verdict:" in prompt


def test_player_analysis_includes_rankings(players, mock_chat):
    player = players[0]

    ranks = analytics_service.get_player_category_ranks(player.id)

    ai_service.analyze_player(player.id)

    prompt = get_sent_prompt(mock_chat)

    for category, rank in ranks.items():
        label = ai_service.CATEGORY_LABELS[category]

        assert (
            f"{label}: rank {rank} out of "
            f"{ai_service.TOTAL_PLAYERS} players"
        ) in prompt


def test_player_analysis_includes_classifications(
    players, mock_chat
):
    player = players[0]

    classifications = (
        analytics_service.classify_player_categories(player.id)
    )

    ai_service.analyze_player(player.id)

    prompt = get_sent_prompt(mock_chat)

    for category, classification in classifications.items():
        label = ai_service.CATEGORY_LABELS[category]

        assert f"{label}: {classification}" in prompt


def test_player_comparison(players, mock_chat):
    main_player, other_player = players

    result = ai_service.analyze_player(
        main_player.id,
        other_player.id,
    )

    assert result == EXPECTED_ANALYSIS

    mock_chat.assert_called_once()

    prompt = get_sent_prompt(mock_chat)

    assert main_player.model_dump_json() in prompt
    assert other_player.model_dump_json() in prompt

    assert "CATEGORY-BY-CATEGORY EVIDENCE" in prompt
    assert "CATEGORY EDGE TOTALS" in prompt
    assert "RANK-GAP TOTALS" in prompt
    assert "Comparison Overview:" in prompt
    assert "Superior Player:" in prompt


def test_comparison_category_evidence():
    main_ranks = {
        "points": 10,
        "rebounds": 40,
        "assists": 20,
    }

    other_ranks = {
        "points": 30,
        "rebounds": 15,
        "assists": 20,
    }

    main_raw = {
        "points": 25,
        "rebounds": 5,
        "assists": 7,
    }

    other_raw = {
        "points": 15,
        "rebounds": 10,
        "assists": 7,
    }

    (
        evidence,
        main_wins,
        other_wins,
        ties,
        main_gap_sum,
        other_gap_sum,
    ) = ai_service._category_evidence(
        "Player A",
        main_ranks,
        main_raw,
        "Player B",
        other_ranks,
        other_raw,
    )

    assert main_wins == 1
    assert other_wins == 1
    assert ties == 1

    assert main_gap_sum == 20
    assert other_gap_sum == 25

    assert "Player A leads by 20 rank positions" in evidence
    assert "Player B leads by 25 rank positions" in evidence
    assert "tied on raw value" in evidence


def test_comparison_turnover_evidence():
    evidence, main_wins, other_wins, ties, _, _ = (
        ai_service._category_evidence(
            "Player A",
            {"turnovers": 10},
            {"turnovers": 1},
            "Player B",
            {"turnovers": 30},
            {"turnovers": 3},
        )
    )

    assert main_wins == 1
    assert other_wins == 0
    assert ties == 0

    assert "Player A better by 2 fewer turnovers" in evidence


def test_comparison_percentage_evidence():
    evidence, main_wins, other_wins, ties, _, _ = (
        ai_service._category_evidence(
            "Player A",
            {"fg_pct": 10},
            {"fg_pct": 55},
            "Player B",
            {"fg_pct": 30},
            {"fg_pct": 45},
        )
    )

    assert main_wins == 1
    assert other_wins == 0
    assert ties == 0

    assert (
        "Player A better by +10 percentage points"
    ) in evidence


def test_analysis_nonexistent_player(
    missing_player_id, mock_chat
):
    result = ai_service.analyze_player(missing_player_id)

    assert result == "Player not found."

    mock_chat.assert_not_called()


def test_analysis_nonexistent_comparison_player(
    players, missing_player_id, mock_chat
):
    result = ai_service.analyze_player(
        players[0].id,
        missing_player_id,
    )

    assert result == "Comparison player not found."

    mock_chat.assert_not_called()


def test_analysis_self_comparison(players, mock_chat):
    player_id = players[0].id

    result = ai_service.analyze_player(player_id, player_id)

    assert result == "A player cannot be compared with themselves."

    mock_chat.assert_not_called()


def test_player_analysis_endpoint(players, mock_chat):
    player = players[0]

    response = client.get(f"/player/{player.id}/analysis")

    assert response.status_code == 200

    data = response.json()

    assert data["player_id"] == player.id
    assert data["compared_with"] is None
    assert data["analysis"] == EXPECTED_ANALYSIS

    assert data["category_ranks"] == (
        analytics_service.get_player_category_ranks(player.id)
    )

    mock_chat.assert_called_once()


def test_player_comparison_endpoint(players, mock_chat):
    main_player, other_player = players

    response = client.get(
        f"/player/{main_player.id}/analysis",
        params={"other_player_id": other_player.id},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["player_id"] == main_player.id
    assert data["compared_with"] == other_player.id
    assert data["analysis"] == EXPECTED_ANALYSIS

    assert len(data["category_ranks"]) == 9

    mock_chat.assert_called_once()


def test_analysis_endpoint_player_not_found(
    missing_player_id, mock_chat
):
    response = client.get(
        f"/player/{missing_player_id}/analysis"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Player not found"

    mock_chat.assert_not_called()


def test_analysis_endpoint_comparison_player_not_found(
    players, missing_player_id, mock_chat
):
    response = client.get(
        f"/player/{players[0].id}/analysis",
        params={"other_player_id": missing_player_id},
    )

    assert response.status_code == 404

    assert response.json()["detail"] == (
        "Comparison player not found"
    )

    mock_chat.assert_not_called()


def test_analysis_endpoint_self_comparison(players, mock_chat):
    player_id = players[0].id

    response = client.get(
        f"/player/{player_id}/analysis",
        params={"other_player_id": player_id},
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Cannot compare a player with themselves"
    )

    mock_chat.assert_not_called()


def test_analysis_endpoint_invalid_player_id(mock_chat):
    response = client.get("/player/ABC/analysis")

    assert response.status_code == 422

    mock_chat.assert_not_called()


def test_analysis_endpoint_invalid_comparison_id(
    players, mock_chat
):
    response = client.get(
        f"/player/{players[0].id}/analysis",
        params={"other_player_id": "ABC"},
    )

    assert response.status_code == 422

    mock_chat.assert_not_called()
