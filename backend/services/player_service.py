import json
from pathlib import Path

from backend.models import Player

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "players.json"


def get_all_players() -> list[Player]:
    with DATA_FILE.open("r", encoding="utf-8") as file:
        player_data = json.load(file)

    return [Player.model_validate(player) for player in player_data]


def get_player_by_id(player_id: int) -> Player | None:
    players = get_all_players()
    for player in players:
        if player.id == player_id:
            return player
    return None
