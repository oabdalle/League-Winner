from pathlib import Path
from stat import S_IMODE
from tempfile import TemporaryDirectory
from backend.models import Player
import pandas as pd
import json

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "nba_2024_25.csv"

OUTPUT_FILE = PROJECT_ROOT / "data" / "players.json"

COLUMN_MAPPING = {
    "PLAYER_ID": "id",
    "PLAYER_NAME": "name",
    "TEAM_ABBREVIATION": "team",
    "GP": "games_played",
    "MIN": "minutes",
    "PTS": "points",
    "REB": "rebounds",
    "AST": "assists",
    "STL": "steals",
    "BLK": "blocks",
    "TOV": "turnovers",
    "FG3M": "threes_made",
    "FG3A": "threes_attempted",
    "FGA": "fg_attempted",
    "FGM": "fg_made",
    "FG_PCT": "fg_pct",
    "FTA": "ft_attempted",
    "FTM": "ft_made",
    "FT_PCT": "ft_pct",
}


def import_players():
    players_df = pd.read_csv(INPUT_FILE)

    duplicate_players = players_df.duplicated(subset=["PLAYER_ID"]).sum()

    if duplicate_players > 0:
        raise ValueError(f"Duplicate players found: {duplicate_players}")

    missing_values = players_df[list(COLUMN_MAPPING.keys())].isna().sum()

    if missing_values.sum() > 0:
        raise ValueError(
            f"Missing values detected:\n{missing_values[missing_values > 0]}"
        )

    cleaned_df = players_df[list(COLUMN_MAPPING.keys())].copy()
    cleaned_df = cleaned_df.rename(columns=COLUMN_MAPPING)

    cleaned_df["fg_pct"] = (cleaned_df["fg_pct"] * 100).round(2)
    cleaned_df["ft_pct"] = (cleaned_df["ft_pct"] * 100).round(2)
    player_records = cleaned_df.to_dict(orient="records")

    return [Player.model_validate(player) for player in player_records]


if __name__ == "__main__":
    validated_players = import_players()

    export_records = [player.model_dump() for player in validated_players]

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with TemporaryDirectory(dir=OUTPUT_FILE.parent) as staging_dir:
        staged_file = Path(staging_dir) / OUTPUT_FILE.name
        with staged_file.open("w", encoding="utf-8") as file:
            json.dump(export_records, file, indent=2)

        if OUTPUT_FILE.exists():
            staged_file.chmod(S_IMODE(OUTPUT_FILE.stat().st_mode))
        staged_file.replace(OUTPUT_FILE)
