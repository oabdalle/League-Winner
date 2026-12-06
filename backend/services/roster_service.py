from backend.services import player_service, analytics_service
from backend.models import Player
from backend.services.player_service import PlayerDataset


class UnknownRosterPlayerError(ValueError):
    """A roster contains an ID outside the player dataset."""


def get_rostered_players(
    player_ids: list[int], *, dataset: PlayerDataset | None = None
) -> list[Player]:
    dataset = dataset if dataset is not None else player_service.get_player_dataset()
    rostered_players = []

    for player_id in player_ids:
        player = dataset.get_player_by_id(player_id)

        if player is None:
            raise UnknownRosterPlayerError(f"Player not found: {player_id}")

        rostered_players.append(player)

    return rostered_players


def calculate_roster_stats(player_ids: list[int]) -> dict[str, float | None]:
    return _calculate_roster_stats(get_rostered_players(player_ids))


def _calculate_roster_stats(rostered_players: list[Player]) -> dict[str, float | None]:
    points = 0
    rebounds = 0
    assists = 0
    steals = 0
    blocks = 0
    threes_made = 0
    turnovers = 0
    fg_made = 0
    fg_attempted = 0
    ft_made = 0
    ft_attempted = 0

    for player in rostered_players:
        points += player.points
        rebounds += player.rebounds
        assists += player.assists
        steals += player.steals
        blocks += player.blocks
        threes_made += player.threes_made
        turnovers += player.turnovers
        fg_made += player.fg_made
        fg_attempted += player.fg_attempted
        ft_made += player.ft_made
        ft_attempted += player.ft_attempted

    fg_percentage = (fg_made / fg_attempted) * 100 if fg_attempted else None
    ft_percentage = (ft_made / ft_attempted) * 100 if ft_attempted else None

    return {
        "points": points,
        "rebounds": rebounds,
        "assists": assists,
        "steals": steals,
        "blocks": blocks,
        "threes_made": threes_made,
        "turnovers": turnovers,
        "fg_percentage": fg_percentage,
        "ft_percentage": ft_percentage,
    }


def calculate_roster_balance(
    player_scores: dict[int, dict[str, float]],
) -> dict[str, float]:

    roster_scores = {}

    for player_score in player_scores.values():
        for category, score in player_score.items():
            roster_scores[category] = roster_scores.get(category, 0.0) + score

    roster_size = len(player_scores)

    for category in roster_scores:
        roster_scores[category] /= roster_size

    return roster_scores


def classify_roster_categories(
    roster_scores: dict[str, float],
) -> dict[str, str] | None:

    classifications = {}

    for category, score in roster_scores.items():
        if score >= 1.5:
            classification = "elite"
        elif score >= 0.75:
            classification = "strong"
        elif score > -0.75:
            classification = "average"
        elif score > -1.5:
            classification = "weak"
        else:
            classification = "very weak"

        classifications[category] = classification

    return classifications


def get_relative_roster_strengths(
    roster_scores: dict[str, float],
) -> dict[str, dict[str, float]]:

    sorted_categories = sorted(
        roster_scores.items(), key=lambda item: item[1], reverse=True
    )

    return {
        "ranked_categories": {
            category: {"rank": index, "score": score}
            for index, (category, score) in enumerate(sorted_categories, start=1)
        },
        "strongest": dict(sorted_categories[:3]),
        "weakest": dict(sorted_categories[-3:]),
    }


def get_roster_category_contributors(
    player_scores: dict[int, dict[str, float]],
) -> dict[str, list[dict]]:
    players = get_rostered_players(list(player_scores))
    return _get_roster_category_contributors(player_scores, players)


def _get_roster_category_contributors(
    player_scores: dict[int, dict[str, float]], players: list[Player]
) -> dict[str, list[dict]]:
    contributions = {}
    players_by_id = {player.id: player for player in players}

    for player_id, scores in player_scores.items():
        player = players_by_id[player_id]

        for category, score in scores.items():
            if category not in contributions:
                contributions[category] = []

            contributions[category].append(
                {
                    "player_id": player_id,
                    "player_name": player.name,
                    "category_score": score,
                }
            )

    for category in contributions:
        contributions[category].sort(
            key=lambda player: player["category_score"], reverse=True
        )

    return contributions


def get_roster_player_scores(
    player_ids: list[int], *, dataset: PlayerDataset | None = None
) -> dict[int, dict[str, float]]:
    dataset = dataset if dataset is not None else player_service.get_player_dataset()
    players = get_rostered_players(player_ids, dataset=dataset)
    return analytics_service.get_dataset_player_scores(
        (player.id for player in players), dataset=dataset
    )


def get_roster_category_scores(
    player_ids: list[int], *, dataset: PlayerDataset | None = None
) -> dict[str, float]:
    player_scores = get_roster_player_scores(player_ids, dataset=dataset)
    return calculate_roster_balance(player_scores)


def get_roster_diagnostics(
    contributors: dict[str, list[dict]], relative_categories: dict
) -> dict:

    ranked_categories = relative_categories["ranked_categories"]

    diagnostics = {}

    for category, category_data in ranked_categories.items():
        players = contributors[category]

        diagnostics[category] = {
            "rank": category_data["rank"],
            "score": category_data["score"],
            "top_contributors": players[:3],
            "bottom_contributors": list(reversed(players[-3:])),
        }

    return diagnostics


MIN_GAMES = 45
MIN_MINUTES = 18


def analyze_player_playtime(player: Player) -> dict:

    low_games = player.games_played < MIN_GAMES
    low_minutes = player.minutes < MIN_MINUTES

    concerns = []

    if low_games:
        concerns.append("limited_availability")

    if low_minutes:
        concerns.append("limited_playing_time")

    return {
        "player_id": player.id,
        "player_name": player.name,
        "games_played": player.games_played,
        "minutes": player.minutes,
        "concerns": concerns,
        "flagged": bool(concerns),
    }


def get_roster_profile(players: list[Player]) -> dict:

    player_profiles = [analyze_player_playtime(player) for player in players]

    flagged_players = [profile for profile in player_profiles if profile["flagged"]]

    low_games_count = sum(
        "limited_availability" in profile["concerns"] for profile in player_profiles
    )

    low_minutes_count = sum(
        "limited_playing_time" in profile["concerns"] for profile in player_profiles
    )

    flagged_count = len(flagged_players)
    roster_size = len(players)

    return {
        "roster_size": roster_size,
        "flagged_count": flagged_count,
        "low_games_count": low_games_count,
        "low_minutes_count": low_minutes_count,
        "flagged_percentage": round(flagged_count / roster_size * 100, 1),
        "high_risk": flagged_count / roster_size >= 0.25,
        "flagged_players": flagged_players,
    }


def get_roster_analysis(player_ids: list[int]) -> dict:
    dataset = player_service.get_player_dataset()
    rostered_players = get_rostered_players(player_ids, dataset=dataset)

    player_scores = analytics_service.get_dataset_player_scores(player_ids, dataset=dataset)

    roster_stats = _calculate_roster_stats(rostered_players)

    roster_scores = calculate_roster_balance(player_scores)

    classifications = classify_roster_categories(roster_scores)

    relative_categories = get_relative_roster_strengths(roster_scores)

    contributors = _get_roster_category_contributors(player_scores, rostered_players)

    roster_diagnostics = get_roster_diagnostics(contributors, relative_categories)

    return {
        "roster_stats": roster_stats,
        "roster_scores": roster_scores,
        "category_classifications": classifications,
        "relative_categories": relative_categories,
        "roster_diagnostics": roster_diagnostics,
        "roster_profile": get_roster_profile(rostered_players),
    }
