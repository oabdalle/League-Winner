from backend.services import analytics_service, roster_service, player_service


def _calculate_roster_category_totals(
    rostered_players,
    all_players,
) -> dict[str, float]:
    """
    Calculate the summed category Z-scores for a roster.

    Reuses the existing player-level Z-score calculations.
    """

    category_totals = {}

    for player in rostered_players:
        player_scores = analytics_service.calculate_player_category_z_scores(
            player, all_players
        )

        for category, score in player_scores.items():
            category_totals[category] = (
                category_totals.get(category, 0.0) + score
            )

    return category_totals


def analyze_trade(
    roster_player_ids: list[int],
    outgoing_player_ids: list[int],
    incoming_player_ids: list[int],
) -> dict:
    """
    Compare roster category strength before and after a proposed trade.
    Uses summed player Z-scores rather than roster averages.
    """

    if not roster_player_ids:
        raise ValueError("Roster cannot be empty.")

    if not outgoing_player_ids or not incoming_player_ids:
        raise ValueError(
            "A trade must include at least one outgoing and one incoming player."
        )

    if len(roster_player_ids) != len(set(roster_player_ids)):
        raise ValueError("Roster contains duplicate players.")

    if len(outgoing_player_ids) != len(set(outgoing_player_ids)):
        raise ValueError("Outgoing players contain duplicates.")

    if len(incoming_player_ids) != len(set(incoming_player_ids)):
        raise ValueError("Incoming players contain duplicates.")

    if not set(outgoing_player_ids).issubset(set(roster_player_ids)):
        raise ValueError("All outgoing players must belong to your roster.")

    if set(incoming_player_ids).intersection(set(roster_player_ids)):
        raise ValueError("Incoming players cannot already be on your roster.")

    updated_roster_ids = [
        player_id
        for player_id in roster_player_ids
        if player_id not in outgoing_player_ids
    ] + incoming_player_ids

    if not 12 <= len(updated_roster_ids) <= 15:
        raise ValueError(
            "The updated roster must contain between 12 and 15 players."
        )

    original_players = roster_service.get_rostered_players(
        roster_player_ids
    )

    updated_players = roster_service.get_rostered_players(
        updated_roster_ids
    )

    all_players = player_service.get_all_players()

    before_scores = _calculate_roster_category_totals(
        original_players,
        all_players,
    )

    after_scores = _calculate_roster_category_totals(
        updated_players,
        all_players,
    )

    category_changes = {
        category: after_scores[category] - before_scores[category]
        for category in before_scores
    }

    return {
        "before": before_scores,
        "after": after_scores,
        "changes": category_changes,
        "roster_player_ids": roster_player_ids,
        "updated_roster_player_ids": updated_roster_ids,
        "outgoing_player_ids": outgoing_player_ids,
        "incoming_player_ids": incoming_player_ids,
    }
