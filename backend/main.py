from fastapi import FastAPI

from backend.models import Player

app = FastAPI(
    title="LeagueWinner API",
    description="AI fantasy basketball analysis",
    version="0.1.0",
)


@app.get("/")
def home():
    return {
        "message": "Welcome to LeagueWinner API",
        "status": "running",
    }

players = [
    {
        "id": 1,
        "name": "Nikola Jokic",
        "team": "DEN",
        "points": 29.6,
        "rebounds": 12.7,
        "assists": 10.2,
    },
    {
        "id": 2,
        "name": "Shai Gilgeous-Alexander",
        "team": "OKC",
        "points": 32.7,
        "rebounds": 5.0,
        "assists": 6.4,
    },
    {
        "id": 3,
        "name": "Victor Wembanyama",
        "team": "SAS",
        "points": 24.3,
        "rebounds": 11.0,
        "assists": 3.7,
    },
]
players = [
    {
        "id": 1,
        "name": "Nikola Jokic",
        "team": "DEN",
        "points": 29.6,
        "rebounds": 12.7,
        "assists": 10.2,
        "steals": 1.8,
        "blocks": 0.6,
        "threes_made": 2.0,
        "fg_pct": 57.6,
        "ft_pct": 80.0,
        "turnovers": 3.8,
    },
    {
        "id": 2,
        "name": "Shai Gilgeous-Alexander",
        "team": "OKC",
        "points": 32.7,
        "rebounds": 5.0,
        "assists": 6.4,
        "steals": 1.7,
        "blocks": 1.0,
        "threes_made": 2.1,
        "fg_pct": 51.9,
        "ft_pct": 89.8,
        "turnovers": 2.4,
    },
    {
        "id": 3,
        "name": "Victor Wembanyama",
        "team": "SAS",
        "points": 24.3,
        "rebounds": 11.0,
        "assists": 3.7,
        "steals": 1.1,
        "blocks": 3.8,
        "threes_made": 3.1,
        "fg_pct": 47.6,
        "ft_pct": 83.6,
        "turnovers": 3.7,
    },
]


@app.get("/players", response_model=list[Player])
def get_players():
    return players