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


def test_two_for_two_trade(player_ids):
    result = analyze_trade(
        roster_player_ids=player_ids[:12],
        outgoing_player_ids=player_ids[:2],
        incoming_player_ids=player_ids[12:14],
    )

    assert len(result["updated_roster_player_ids"]) == 12
    assert len(result["changes"]) == 9

    assert result["updated_roster_player_ids"] == (
        player_ids[2:12] + player_ids[12:14]
    )


def test_one_for_two_trade(player_ids):
    result = analyze_trade(
        roster_player_ids=player_ids[:12],
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=player_ids[12:14],
    )

    assert len(result["updated_roster_player_ids"]) == 13

    assert result["updated_roster_player_ids"] == (
        player_ids[1:12] + player_ids[12:14]
    )


def test_three_for_three_trade(player_ids):
    result = analyze_trade(
        roster_player_ids=player_ids[:12],
        outgoing_player_ids=player_ids[:3],
        incoming_player_ids=player_ids[12:15],
    )

    assert len(result["updated_roster_player_ids"]) == 12

    assert result["updated_roster_player_ids"] == (
        player_ids[3:12] + player_ids[12:15]
    )


def test_empty_roster(player_ids):
    with pytest.raises(ValueError, match="Roster cannot be empty"):
        analyze_trade(
            roster_player_ids=[],
            outgoing_player_ids=[player_ids[0]],
            incoming_player_ids=[player_ids[12]],
        )


def test_empty_outgoing_players(player_ids):
    with pytest.raises(ValueError, match="A trade must include"):
        analyze_trade(
            roster_player_ids=player_ids[:12],
            outgoing_player_ids=[],
            incoming_player_ids=[player_ids[12]],
        )


def test_empty_incoming_players(player_ids):
    with pytest.raises(ValueError, match="A trade must include"):
        analyze_trade(
            roster_player_ids=player_ids[:12],
            outgoing_player_ids=[player_ids[0]],
            incoming_player_ids=[],
        )


def test_duplicate_roster_players(player_ids):
    with pytest.raises(
        ValueError,
        match="Roster contains duplicate players",
    ):
        analyze_trade(
            roster_player_ids=player_ids[:12] + [player_ids[0]],
            outgoing_player_ids=[player_ids[0]],
            incoming_player_ids=[player_ids[12]],
        )


def test_duplicate_outgoing_players(player_ids):
    with pytest.raises(
        ValueError,
        match="Outgoing players contain duplicates",
    ):
        analyze_trade(
            roster_player_ids=player_ids[:12],
            outgoing_player_ids=[player_ids[0], player_ids[0]],
            incoming_player_ids=[player_ids[12]],
        )


def test_duplicate_incoming_players(player_ids):
    with pytest.raises(
        ValueError,
        match="Incoming players contain duplicates",
    ):
        analyze_trade(
            roster_player_ids=player_ids[:12],
            outgoing_player_ids=[player_ids[0]],
            incoming_player_ids=[player_ids[12], player_ids[12]],
        )


def test_incoming_player_already_on_roster(player_ids):
    with pytest.raises(
        ValueError,
        match="Incoming players cannot already be on your roster",
    ):
        analyze_trade(
            roster_player_ids=player_ids[:12],
            outgoing_player_ids=[player_ids[0]],
            incoming_player_ids=[player_ids[1]],
        )


def test_trade_below_minimum_roster_size(player_ids):
    with pytest.raises(
        ValueError,
        match="The updated roster must contain between 12 and 15 players",
    ):
        analyze_trade(
            roster_player_ids=player_ids[:12],
            outgoing_player_ids=player_ids[:2],
            incoming_player_ids=[player_ids[12]],
        )


def test_trade_above_maximum_roster_size(player_ids):
    with pytest.raises(
        ValueError,
        match="The updated roster must contain between 12 and 15 players",
    ):
        analyze_trade(
            roster_player_ids=player_ids[:15],
            outgoing_player_ids=[player_ids[0]],
            incoming_player_ids=player_ids[15:17],
        )


def test_trade_at_maximum_roster_size(player_ids):
    result = analyze_trade(
        roster_player_ids=player_ids[:14],
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=player_ids[14:16],
    )

    assert len(result["updated_roster_player_ids"]) == 15


def test_nonexistent_incoming_player(player_ids):
    missing_id = max(player_ids) + 1

    with pytest.raises(ValueError, match="Player not found"):
        analyze_trade(
            roster_player_ids=player_ids[:12],
            outgoing_player_ids=[player_ids[0]],
            incoming_player_ids=[missing_id],
        )


def test_nonexistent_roster_player(player_ids):
    missing_id = max(player_ids) + 1

    with pytest.raises(ValueError, match="Player not found"):
        analyze_trade(
            roster_player_ids=player_ids[:11] + [missing_id],
            outgoing_player_ids=[player_ids[0]],
            incoming_player_ids=[player_ids[12]],
        )


def test_original_roster_is_not_modified(player_ids):
    roster = player_ids[:12]
    original_roster = roster.copy()

    analyze_trade(
        roster_player_ids=roster,
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=[player_ids[12]],
    )

    assert roster == original_roster


def test_trade_result_structure(player_ids):
    result = analyze_trade(
        roster_player_ids=player_ids[:12],
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=[player_ids[12]],
    )

    assert set(result) == {
        "before",
        "after",
        "changes",
        "roster_player_ids",
        "updated_roster_player_ids",
        "outgoing_player_ids",
        "incoming_player_ids",
    }

    assert result["roster_player_ids"] == player_ids[:12]
    assert result["outgoing_player_ids"] == [player_ids[0]]
    assert result["incoming_player_ids"] == [player_ids[12]]


def test_trade_category_keys(player_ids):
    result = analyze_trade(
        roster_player_ids=player_ids[:12],
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=[player_ids[12]],
    )

    expected_categories = {
        "points",
        "rebounds",
        "assists",
        "steals",
        "blocks",
        "threes_made",
        "fg_percentage",
        "ft_percentage",
        "turnovers",
    }

    assert set(result["before"]) == expected_categories
    assert set(result["after"]) == expected_categories
    assert set(result["changes"]) == expected_categories


def test_trade_changes_match_roster_averaged_player_z_scores(player_ids):
    from backend.services import analytics_service
    from backend.services import player_service

    all_players = player_service.get_all_players()

    outgoing_player = player_service.get_player_by_id(
        player_ids[0]
    )

    incoming_player = player_service.get_player_by_id(
        player_ids[12]
    )

    outgoing_scores = (
        analytics_service.calculate_player_category_z_scores(
            outgoing_player,
            all_players,
        )
    )

    incoming_scores = (
        analytics_service.calculate_player_category_z_scores(
            incoming_player,
            all_players,
        )
    )

    roster = player_ids[:12]
    result = analyze_trade(
        roster_player_ids=roster,
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=[player_ids[12]],
    )

    for category in outgoing_scores:
        expected_change = (
            incoming_scores[category] - outgoing_scores[category]
        ) / len(roster)

        assert result["changes"][category] == pytest.approx(
            expected_change,
            abs=1e-9,
        )


def test_reversing_trade_reverses_category_changes(player_ids):
    original_roster = player_ids[:12]

    forward_trade = analyze_trade(
        roster_player_ids=original_roster,
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=[player_ids[12]],
    )

    reverse_trade = analyze_trade(
        roster_player_ids=forward_trade["updated_roster_player_ids"],
        outgoing_player_ids=[player_ids[12]],
        incoming_player_ids=[player_ids[0]],
    )

    assert set(reverse_trade["updated_roster_player_ids"]) == (
        set(original_roster)
    )

    for category in forward_trade["changes"]:
        assert reverse_trade["changes"][category] == pytest.approx(
            -forward_trade["changes"][category],
            abs=1e-9,
        )
