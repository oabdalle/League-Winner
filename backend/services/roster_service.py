from backend.services import player_service, analytics_service
from backend.models import Player


def get_rostered_players(player_ids: list[int]) -> list[Player] | None:
    rostered_players = []

    for player_id in player_ids:
        player = player_service.get_player_by_id(player_id)

        if player is None:
            raise ValueError("Player not found!")

        rostered_players.append(player)

    return rostered_players


def calculate_roster_stats(player_ids: list[int]) -> dict[str, float]:
    rostered_players = get_rostered_players(player_ids)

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

    fg_percentage = (fg_made / fg_attempted) * 100
    ft_percentage = (ft_made / ft_attempted) * 100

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


def calculate_roster_balance(player_ids: list[int]) -> dict[str, float]:
    rostered_players = get_rostered_players(player_ids)
    all_players = player_service.get_all_players()

    roster_scores = {}

    for player in rostered_players:

        player_score = analytics_service.calculate_player_category_z_scores(
            player, all_players
        )

        for category, score in player_score.items():
            roster_scores[category] = roster_scores.get(category, 0.0) + score

    roster_size = len(rostered_players)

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
        "strongest": dict(sorted_categories[:3]),
        "weakest": dict(sorted_categories[-3:]),
    }


def get_roster_analysis(player_ids: list[int]) -> dict:

    roster_stats = calculate_roster_stats(player_ids)

    roster_scores = calculate_roster_balance(player_ids)

    classifications = classify_roster_categories(roster_scores)

    relative_categories = get_relative_roster_strengths(roster_scores)

    return {
        "roster_stats": roster_stats,
        "roster_scores": roster_scores,
        "category_classifications": classifications,
        "relative_categories": relative_categories,
    }
