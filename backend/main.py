from fastapi import FastAPI

from backend.models import Player
from backend.services.player_service import get_all_players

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


@app.get("/players", response_model=list[Player])
def get_players():
    return get_all_players()