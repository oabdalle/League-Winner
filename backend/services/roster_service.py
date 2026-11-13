from backend.services import player_service
from backend.models import Player


def get_rostered_players(player_ids: list[int]) -> list[Player] | None:
    rostered_players = []

    for player_id in player_ids:
        player = player_service.get_player_by_id(player_id)

        if player is None:
            raise ValueError("Player not found!")

        rostered_players.append(player)

    return rostered_players
