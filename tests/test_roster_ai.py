import pytest

from backend.services import ai_service, roster_service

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


@pytest.mark.usefixtures("requires_ollama")
def test_roster_ai():

    response = ai_service.analyze_roster(PLAYER_IDS)
    result = roster_service.get_roster_analysis(PLAYER_IDS)

    assert response["roster_scores"] == result["roster_scores"]
    assert response["analysis"]

    for category, data in sorted(
        result["roster_diagnostics"].items(), key=lambda item: item[1]["rank"]
    ):
        print(data["rank"], category, round(data["score"], 3))

    print("\n===== AI ROSTER DIAGNOSTICS =====\n")
    print(response)


if __name__ == "__main__":
    test_roster_ai()
