from backend.services.roster_service import get_relative_roster_strengths


def test_relative_roster_strengths():
    scores = {
        "points": 0.5,
        "rebounds": 1.2,
        "assists": -0.2,
        "steals": 0.8,
        "blocks": 1.5,
        "threes_made": -0.7,
        "turnovers": -0.5,
        "fg_percentage": 0.1,
        "ft_percentage": -1.0,
    }

    result = get_relative_roster_strengths(scores)

    assert list(result["strongest"]) == ["blocks", "rebounds", "steals"]

    assert set(result["weakest"]) == {"ft_percentage", "threes_made", "turnovers"}
