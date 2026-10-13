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


@app.get("/players", response_model=list[Player])
def get_players():
    return players