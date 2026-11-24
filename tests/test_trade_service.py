import pytest

from backend.services.trade_service import analyze_trade
from backend.services.player_service import get_all_players


@pytest.fixture(scope="module")
def player_ids():
    players = get_all_players()
    assert len(players) >= 14
    return [player.id for player in players]


def test_one_for_one_trade(player_ids):
    result = analyze_trade(
        roster_player_ids=player_ids[:12],
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=[player_ids[12]],
    )

    assert len(result["before"]) == 9
    assert len(result["after"]) == 9
    assert len(result["changes"]) == 9
    assert len(result["updated_roster_player_ids"]) == 12


def test_two_for_one_trade(player_ids):
    result = analyze_trade(
        roster_player_ids=player_ids[:13],
        outgoing_player_ids=player_ids[:2],
        incoming_player_ids=[player_ids[13]],
    )

    assert len(result["changes"]) == 9
    assert len(result["updated_roster_player_ids"]) == 12


def test_invalid_outgoing_player(player_ids):
    with pytest.raises(ValueError, match="All outgoing players"):
        analyze_trade(
            roster_player_ids=player_ids[:12],
            outgoing_player_ids=[999999999],
            incoming_player_ids=[player_ids[12]],
        )


def test_category_changes_are_calculated_correctly(player_ids):
    result = analyze_trade(
        roster_player_ids=player_ids[:12],
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=[player_ids[12]],
    )

    for category in result["before"]:
        expected_change = (
            result["after"][category] - result["before"][category]
        )
        assert result["changes"][category] == pytest.approx(expected_change)
