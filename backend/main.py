from fastapi import FastAPI, HTTPException

from backend.models import Player, ChatRequest
from backend.services.player_service import (
    get_all_players,
    get_player_by_id,
)
from backend.services.ai_service import generate_response
import json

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


@app.get("/player/{player_id}", response_model=Player)
def get_player(player_id: int):
    player = get_player_by_id(player_id)

    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")

    return player


@app.post("/ai/chat", response_model=dict)
def ai_chat(load: ChatRequest):
    prompt = load.prompt
    response = generate_response(prompt)
    return {"response": response}
