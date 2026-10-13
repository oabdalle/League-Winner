from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "raw" / "nba_2024_25.csv"
)


def import_players():
    players_df = pd.read_csv(INPUT_FILE)
    players_df = players_df.rename(columns={
        "PLAYER_ID": "id",
        "PLAYER_NAME": "name",
        "TEAM_ABBREVIATION": "team",
        "GP": "games_played",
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
        "FT_PCT": "ft_pct"
    })
    players = players_df[[
        "id",
        "name",
        "team",
        "games_played",
        "points",
        "rebounds",
        "assists",
        "steals",
        "blocks",
        "turnovers",
        "threes_made",
        "threes_attempted",
        "fg_attempted",
        "fg_made",
        "fg_pct",
        "ft_attempted",
        "ft_made",
        "ft_pct"
    ]].copy()

    players["fg_pct"] = players["fg_pct"] * 100
    players["ft_pct"] = players["ft_pct"] * 100
    
    return players

if __name__ == "__main__":
    players = import_players()
    print(players.head())