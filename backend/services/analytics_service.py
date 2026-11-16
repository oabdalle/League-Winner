from backend.services import player_service

FANTASY_CATEGORIES = (
    "points",
    "rebounds",
    "assists",
    "steals",
    "blocks",
    "threes_made",
    "fg_pct",
    "ft_pct",
    "turnovers",
)


def get_category_rank(player_id: int, category: str) -> int | None:
    if category not in FANTASY_CATEGORIES:
        raise ValueError(f"Ineligible category: {category}")

    player = player_service.get_player_by_id(player_id)

    if player is None:
        return None

    all_players = player_service.get_all_players()

    reverse = category != "turnovers"

    sorted_players = sorted(
        all_players,
        key=lambda player: getattr(player, category),
        reverse=reverse,
    )

    rank = 0
    previous_value = None

    for position, player in enumerate(sorted_players, start=1):
        current_value = getattr(player, category)

        if current_value != previous_value:
            rank = position

        if player.id == player_id:
            return rank

        previous_value = current_value

    return None


def get_player_category_ranks(player_id: int) -> dict[str, int] | None:

    player = player_service.get_player_by_id(player_id)

    if player is None:
        return None

    ranks: dict[str, int] = {}

    for category in FANTASY_CATEGORIES:
        rank = get_category_rank(player_id, category)

        if rank is None:
            return None

        ranks[category] = rank

    return ranks


def classify_player_categories(player_id: int) -> dict[str, str] | None:
    ranks = get_player_category_ranks(player_id)

    if ranks is None:
        return None

    classifications = {}

    for category, rank in ranks.items():
        if rank <= 30:
            classification = "elite"
        elif rank <= 114:
            classification = "strong"
        elif rank <= 228:
            classification = "above average"
        elif rank <= 341:
            classification = "average"
        elif rank <= 455:
            classification = "below average"
        else:
            classification = "weak"

        classifications[category] = classification

    return classifications
