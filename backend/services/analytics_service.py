from collections.abc import Iterable
from statistics import mean, pstdev
from threading import Lock
from weakref import WeakKeyDictionary

from backend.models import Player
from backend.services import player_service
from backend.services.player_service import PlayerDataset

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

_analytics_lock = Lock()
# Older indexes stay available while a request still holds their dataset.
_rank_cache: WeakKeyDictionary[PlayerDataset, dict[int, dict[str, int]]] = WeakKeyDictionary()
_score_cache: WeakKeyDictionary[PlayerDataset, dict[int, dict[str, float]]] = WeakKeyDictionary()


def _rank_players(players: list[Player]) -> dict[int, dict[str, int]]:
    ranks: dict[int, dict[str, int]] = {player.id: {} for player in players}

    for category in FANTASY_CATEGORIES:
        sorted_players = sorted(
            players,
            key=lambda player: getattr(player, category),
            reverse=category != "turnovers",
        )
        rank = 0
        previous_value = None

        for position, player in enumerate(sorted_players, start=1):
            current_value = getattr(player, category)
            if current_value != previous_value:
                rank = position

            ranks[player.id].setdefault(category, rank)
            previous_value = current_value

    return ranks


def get_category_rank(player_id: int, category: str) -> int | None:
    if category not in FANTASY_CATEGORIES:
        raise ValueError(f"Ineligible category: {category}")

    ranks = get_player_category_ranks(player_id)
    return ranks[category] if ranks is not None else None


def get_player_category_ranks(
    player_id: int, *, dataset: PlayerDataset | None = None
) -> dict[str, int] | None:
    dataset = dataset if dataset is not None else player_service.get_player_dataset()
    with _analytics_lock:
        league_ranks = _rank_cache.get(dataset)
        if league_ranks is None:
            league_ranks = _rank_players(dataset.get_all_players())
            _rank_cache[dataset] = league_ranks

    player_ranks = league_ranks.get(player_id)
    return player_ranks.copy() if player_ranks is not None else None


def classify_player_categories(player_id: int) -> dict[str, str] | None:
    ranks = get_player_category_ranks(player_id)
    if ranks is None:
        return None

    return classify_category_ranks(ranks)


def classify_category_ranks(ranks: dict[str, int]) -> dict[str, str]:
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
    return _score_counting_categories(player, _counting_baselines(all_players))


def _counting_baselines(all_players: list[Player]) -> dict[str, tuple[float, float]]:
    baselines = {}
    for category, attribute in COUNTING_CATEGORIES.items():
        values = [getattr(current_player, attribute) for current_player in all_players]
        baselines[category] = mean(values), pstdev(values)

    return baselines


def _score_counting_categories(
    player: Player, baselines: dict[str, tuple[float, float]]
) -> dict[str, float]:
    scores = {}
    for category, attribute in COUNTING_CATEGORIES.items():
        z_score = calculate__player_z_score(
            getattr(player, attribute), *baselines[category]
        )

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
    return _score_shooting_categories(player, _shooting_baselines(all_players))


def _shooting_baselines(all_players: list[Player]) -> dict[str, tuple[float, float, float]]:
    baselines = {}
    for category, (made_attribute, attempted_attribute) in SHOOTING_CATEGORIES.items():

        reference_percentage = calculate_reference_shooting_percentage(
            all_players, made_attribute, attempted_attribute
        )

        impacts = [
            calculate_efficiency_impact(
                player, made_attribute, attempted_attribute, reference_percentage
            )
            for player in all_players
        ]
        baselines[category] = reference_percentage, mean(impacts), pstdev(impacts)

    return baselines


def _score_shooting_categories(
    player: Player, baselines: dict[str, tuple[float, float, float]]
) -> dict[str, float]:
    z_scores = {}
    for category, (made_attribute, attempted_attribute) in SHOOTING_CATEGORIES.items():
        reference_percentage, average, standard_deviation = baselines[category]

        player_impact = calculate_efficiency_impact(
            player, made_attribute, attempted_attribute, reference_percentage
        )

        z_scores[category] = calculate__player_z_score(
            player_impact, average, standard_deviation
        )

    return z_scores


def calculate_player_category_z_scores(
    player: Player, all_players: list[Player]
) -> dict[str, float]:

    counting_stats_scores = calculate_counting_category_z_scores(player, all_players)
    shooting_stats_scores = calculate_shooting_z_scores(player, all_players)

    return {**counting_stats_scores, **shooting_stats_scores}


def _score_players(players: list[Player]) -> dict[int, dict[str, float]]:
    if not players:
        return {}

    counting_baselines = _counting_baselines(players)
    shooting_baselines = _shooting_baselines(players)
    scores: dict[int, dict[str, float]] = {}
    for player in players:
        scores.setdefault(
            player.id,
            {
                **_score_counting_categories(player, counting_baselines),
                **_score_shooting_categories(player, shooting_baselines),
            },
        )

    return scores


def get_dataset_player_scores(
    player_ids: Iterable[int], *, dataset: PlayerDataset
) -> dict[int, dict[str, float]]:
    with _analytics_lock:
        league_scores = _score_cache.get(dataset)
        if league_scores is None:
            league_scores = _score_players(dataset.get_all_players())
            _score_cache[dataset] = league_scores

    return {player_id: league_scores[player_id].copy() for player_id in player_ids}
