
from pathlib import Path

from nba_api.stats.endpoints import leaguedashplayerstats


SEASON = "2024-25"

PROJECT_ROOT = Path(__file__).resolve().parents[1]

OUTPUT_FILE = (
    PROJECT_ROOT / "data" / "raw" / "nba_2024_25.csv"
)


def download_player_stats():
    print(f"Downloading NBA statistics for {SEASON}...")

    response = leaguedashplayerstats.LeagueDashPlayerStats(
        season=SEASON,
        season_type_all_star="Regular Season",
        per_mode_detailed="PerGame",
        timeout=60,
    )

    players_df = response.get_data_frames()[0]

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    players_df.to_csv(OUTPUT_FILE, index=False)

    print(f"Downloaded {len(players_df)} player records.")
    print(f"Saved to: {OUTPUT_FILE}")
    print(players_df.head())

if __name__ == "__main__":
    download_player_stats()
