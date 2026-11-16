from backend.services import player_service
from backend.models import Player
from statistics import mean, pstdev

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

COUNTING_CATEGORIES = {
    "points": "points",
    "rebounds": "rebounds",
    "assists": "assists",
    "steals": "steals",
    "blocks": "blocks",
    "threes_made": "threes_made",
    "turnovers": "turnovers",
}

SHOOTING_CATEGORIES = {
    "fg_percentage": ("fg_made", "fg_attempted"),
    "ft_percentage": ("ft_made", "ft_attempted"),
}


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


def calculate_counting_category_z_scores(
    player: Player, all_players: list[Player]
) -> dict[str, float]:
    scores = {}

    for category, attribute in COUNTING_CATEGORIES.items():

        values = [getattr(current_player, attribute) for current_player in all_players]

        average = mean(values)
        standard_deviation = pstdev(values)

        player_value = getattr(player, attribute)

        z_score = calculate__player_z_score(player_value, average, standard_deviation)

        if category == "turnovers":
            z_score = -z_score

        scores[category] = z_score

    return scores


def calculate__player_z_score(
    player_value: float, average: float, standard_deviation: float
) -> float:

    if standard_deviation == 0:
        return 0.0

    return (player_value - average) / standard_deviation


def calculate_reference_shooting_percentage(
    all_players: list[Player], made_attribute: str, attempted_attribute: str
) -> float:

    total_made = sum(getattr(player, made_attribute) for player in all_players)

    total_attempted = sum(
        getattr(player, attempted_attribute) for player in all_players
    )

    if total_attempted == 0:
        return 0.0

    return total_made / total_attempted


def calculate_efficiency_impact(
    player: Player, made: str, attempted: str, league_percentage: float
) -> float:

    player_made = getattr(player, made)
    player_attempted = getattr(player, attempted)

    return player_made - (player_attempted * league_percentage)


def calculate_shooting_z_scores(
    player: Player, all_players: list[Player]
) -> dict[str, float]:

    z_scores = {}

    for category, attributes in SHOOTING_CATEGORIES.items():

        made_attribute, attempted_attribute = attributes

        reference_percentage = calculate_reference_shooting_percentage(
            all_players, made_attribute, attempted_attribute
        )

        impacts = [
            calculate_efficiency_impact(
                players, made_attribute, attempted_attribute, reference_percentage
            )
            for players in all_players
        ]

        player_impact = calculate_efficiency_impact(
            player, made_attribute, attempted_attribute, reference_percentage
        )

        z_scores[category] = calculate__player_z_score(
            player_impact, mean(impacts), pstdev(impacts)
        )

    return z_scores


def calculate_player_category_z_scores(
    player: Player, all_players: list[Player]
) -> dict[str, float]:

    counting_stats_scores = calculate_counting_category_z_scores(player, all_players)
    shooting_stats_scores = calculate_shooting_z_scores(player, all_players)

    return {**counting_stats_scores, **shooting_stats_scores}
