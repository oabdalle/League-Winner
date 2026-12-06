import pytest
from types import SimpleNamespace
from fastapi.testclient import TestClient

from backend.main import app
from backend.services import analytics_service, player_service


client = TestClient(app)


@pytest.fixture
def sample_players(monkeypatch):
    players = [
        SimpleNamespace(id=1, points=30, turnovers=4),
        SimpleNamespace(id=2, points=20, turnovers=2),
        SimpleNamespace(id=3, points=20, turnovers=1),
        SimpleNamespace(id=4, points=10, turnovers=3),
    ]

    monkeypatch.setattr(
        player_service,
        "get_all_players",
        lambda: players,
    )

    monkeypatch.setattr(
        player_service,
        "get_player_by_id",
        lambda player_id: next(
            (player for player in players if player.id == player_id),
            None,
        ),
    )

    return players


def test_standard_category_ranking(sample_players):
    assert analytics_service.get_category_rank(1, "points") == 1
    assert analytics_service.get_category_rank(4, "points") == 4


def test_turnover_ranking(sample_players):
    assert analytics_service.get_category_rank(3, "turnovers") == 1
    assert analytics_service.get_category_rank(1, "turnovers") == 4


def test_tied_category_rankings(sample_players):
    assert analytics_service.get_category_rank(2, "points") == 2
    assert analytics_service.get_category_rank(3, "points") == 2
    assert analytics_service.get_category_rank(4, "points") == 4


def test_invalid_category(sample_players):
    with pytest.raises(ValueError, match="Ineligible category"):
        analytics_service.get_category_rank(1, "invalid_category")


def test_nonexistent_player_rank(sample_players):
    assert analytics_service.get_category_rank(999, "points") is None


def test_nonexistent_player_category_ranks(sample_players):
    assert analytics_service.get_player_category_ranks(999) is None


def test_all_player_category_rankings():
    player = player_service.get_all_players()[0]

    ranks = analytics_service.get_player_category_ranks(player.id)

    assert ranks is not None
    assert len(ranks) == 9
    assert set(ranks) == set(analytics_service.FANTASY_CATEGORIES)

    player_count = len(player_service.get_all_players())

    for rank in ranks.values():
        assert isinstance(rank, int)
        assert 1 <= rank <= player_count


@pytest.mark.parametrize(
    "rank, expected_classification",
    [
        (1, "elite"),
        (30, "elite"),
        (31, "strong"),
        (114, "strong"),
        (115, "above average"),
        (228, "above average"),
        (229, "average"),
        (341, "average"),
        (342, "below average"),
        (455, "below average"),
        (456, "weak"),
        (569, "weak"),
    ],
)
def test_category_classification_boundaries(
    monkeypatch, rank, expected_classification
):
    monkeypatch.setattr(
        analytics_service,
        "get_player_category_ranks",
        lambda player_id: {"points": rank},
    )

    result = analytics_service.classify_player_categories(1)

    assert result["points"] == expected_classification


def test_classification_nonexistent_player(sample_players):
    assert analytics_service.classify_player_categories(999) is None


def test_player_rankings_endpoint():
    player = player_service.get_all_players()[0]

    response = client.get(f"/player/{player.id}/ranks")

    assert response.status_code == 200

    data = response.json()

    assert data["player_id"] == player.id
    assert len(data["category_ranks"]) == 9
    assert set(data["category_ranks"]) == set(
        analytics_service.FANTASY_CATEGORIES
    )


def test_player_rankings_endpoint_not_found():
    players = player_service.get_all_players()
    missing_id = max(player.id for player in players) + 1

    response = client.get(f"/player/{missing_id}/ranks")

    assert response.status_code == 404
    assert response.json()["detail"] == "Player not found"


def test_player_rankings_endpoint_invalid_id():
    response = client.get("/player/ABC/ranks")

    assert response.status_code == 422
