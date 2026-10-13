from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT / "data" / "raw" / "nba_2024_25.csv"
)

COLUMN_MAPPING = {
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
    "FT_PCT": "ft_pct",
}

def import_players():
    players_df = pd.read_csv(INPUT_FILE)
    cleaned_df = players_df[list(COLUMN_MAPPING.keys())].copy()
    cleaned_df = cleaned_df.rename(columns=COLUMN_MAPPING)
    
    cleaned_df["fg_pct"] = cleaned_df["fg_pct"] * 100
    cleaned_df["ft_pct"] = cleaned_df["ft_pct"] * 100
    
    return cleaned_df

if __name__ == "__main__":
    cleaned_df = import_players()
   
    print(cleaned_df.head())
    print(f"\nDataset shape: {cleaned_df.shape}")
    print(f"Total players: {len(cleaned_df)}")