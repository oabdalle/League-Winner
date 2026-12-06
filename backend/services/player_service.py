import json
from collections.abc import Iterable
from os import fstat, stat_result
from pathlib import Path
from threading import Lock

from backend.models import Player

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "players.json"


class PlayerDataset:
    def __init__(self, players: Iterable[Player]):
        self._players = tuple(player.model_copy() for player in players)
        self._by_id: dict[int, Player] = {}
        for player in self._players:
            self._by_id.setdefault(player.id, player)

    def get_all_players(self) -> list[Player]:
        return [player.model_copy() for player in self._players]

    def get_player_by_id(self, player_id: int) -> Player | None:
        player = self._by_id.get(player_id)
        return player.model_copy() if player is not None else None


_dataset_lock = Lock()
_dataset_cache: tuple[tuple[Path, int, int, int, int, int], PlayerDataset] | None = None


def _dataset_version(
    path: Path, stat: stat_result
) -> tuple[Path, int, int, int, int, int]:
    return path, stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns


def get_player_dataset() -> PlayerDataset:
    """Return one validated snapshot of the current player file."""
    global _dataset_cache

    with _dataset_lock:
        path = DATA_FILE
        version = _dataset_version(path, path.stat())
        if _dataset_cache is not None and _dataset_cache[0] == version:
            return _dataset_cache[1]

        with path.open("r", encoding="utf-8") as file:
            version = _dataset_version(path, fstat(file.fileno()))
            dataset = PlayerDataset(Player.model_validate(row) for row in json.load(file))

        _dataset_cache = version, dataset
        return dataset


def get_all_players() -> list[Player]:
    return get_player_dataset().get_all_players()


def get_player_by_id(player_id: int) -> Player | None:
    return get_player_dataset().get_player_by_id(player_id)
