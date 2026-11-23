from backend.services import roster_service, ai_service
import pytest

PLAYER_IDS = [
    1642259,
    1630578,
    1641708,
    1630162,
    1642422,
    1631248,
    1641752,
    1629626,
    1630314,
    1628971,
    1629629,
    1631096,
]


def test_roster_diagnostics():
    """Test category rankings and player contributions."""

    result = roster_service.get_roster_analysis(PLAYER_IDS)

    assert "roster_stats" in result
    assert "roster_scores" in result
    assert "category_classifications" in result
    assert "relative_categories" in result
    assert "roster_diagnostics" in result

    diagnostics = result["roster_diagnostics"]

    assert len(diagnostics) == 9

    ranks = sorted(data["rank"] for data in diagnostics.values())

    assert ranks == list(range(1, 10))

    for category, data in diagnostics.items():

        assert len(data["top_contributors"]) == 3
        assert len(data["bottom_contributors"]) == 3

        print(f"\n#{data['rank']} - {category}")

        print("Top 3 Contributors:")
        for player in data["top_contributors"]:
            print(player["player_name"], round(player["category_score"], 3))

        print("Bottom 3 Contributors:")
        for player in data["bottom_contributors"]:
            print(player["player_name"], round(player["category_score"], 3))


def test_category_rankings_are_sorted():
    """Verify roster categories are ranked by descending score."""

    result = roster_service.get_roster_analysis(PLAYER_IDS)

    diagnostics = result["roster_diagnostics"]

    ranked = sorted(diagnostics.values(), key=lambda data: data["rank"])

    scores = [data["score"] for data in ranked]

    assert scores == sorted(scores, reverse=True)


def test_contributors_are_sorted():
    """Verify top contributors have higher scores than bottom contributors."""

    result = roster_service.get_roster_analysis(PLAYER_IDS)

    diagnostics = result["roster_diagnostics"]

    for category, data in diagnostics.items():

        top = data["top_contributors"]
        bottom = data["bottom_contributors"]

        top_scores = [player["category_score"] for player in top]

        bottom_scores = [player["category_score"] for player in bottom]

        assert top_scores == sorted(top_scores, reverse=True)

        assert bottom_scores == sorted(bottom_scores)


if __name__ == "__main__":
    pytest.main(["-v", "-s", __file__])
