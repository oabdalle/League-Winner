from backend.services import roster_service


def analyze_trade(
    roster_player_ids: list[int],
    outgoing_player_ids: list[int],
    incoming_player_ids: list[int],
) -> dict:
    """Compare the before and after rosters using Roster Composition scores."""
    if not roster_player_ids:
        raise ValueError("Roster cannot be empty.")

    if not outgoing_player_ids or not incoming_player_ids:
        raise ValueError(
            "A trade must include at least one outgoing and one incoming player."
        )

    roster_ids = set(roster_player_ids)
    outgoing_ids = set(outgoing_player_ids)
    incoming_ids = set(incoming_player_ids)

    if len(roster_player_ids) != len(roster_ids):
        raise ValueError("Roster contains duplicate players.")

    if len(outgoing_player_ids) != len(outgoing_ids):
        raise ValueError("Outgoing players contain duplicates.")

    if len(incoming_player_ids) != len(incoming_ids):
        raise ValueError("Incoming players contain duplicates.")

    if not outgoing_ids.issubset(roster_ids):
        raise ValueError("All outgoing players must belong to your roster.")

    if incoming_ids.intersection(roster_ids):
        raise ValueError("Incoming players cannot already be on your roster.")

    updated_roster_ids = [
        player_id for player_id in roster_player_ids if player_id not in outgoing_ids
    ] + incoming_player_ids

    if not 12 <= len(updated_roster_ids) <= 15:
        raise ValueError("The updated roster must contain between 12 and 15 players.")

    before_analysis = roster_service.get_roster_analysis(roster_player_ids)
    after_analysis = roster_service.get_roster_analysis(updated_roster_ids)
    before_scores = before_analysis["roster_scores"]
    after_scores = after_analysis["roster_scores"]
    category_changes = {
        category: after_scores[category] - before_score
        for category, before_score in before_scores.items()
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
