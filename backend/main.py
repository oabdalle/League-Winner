from fastapi import FastAPI, HTTPException

from backend.models import (
    Player,
    ChatRequest,
    RosterRequest,
    StrategyQuestion,
    TradeRequest,
)
from backend.response_models import (
    ChatResponse,
    HomeResponse,
    PlayerAnalysisResponse,
    PlayerRanksResponse,
    RosterAnalysisResponse,
    StrategyAnswerResponse,
    TradeAnalysisResponse,
)
from backend.services.rag_service import answer_strategy_question
from backend.services.player_service import (
    get_all_players,
    get_player_by_id,
    get_player_dataset,
)
from backend.services.ai_service import (
    generate_response,
    analyze_player,
    analyze_roster,
)
from backend.services.analytics_service import get_player_category_ranks
from backend.services.roster_service import UnknownRosterPlayerError
from backend.services.trade_service import analyze_trade as calculate_trade
from backend.services.trade_service import generate_trade_analysis

app = FastAPI(
    title="LeagueWinner API",
    description="AI fantasy basketball analysis",
    version="0.1.0",
)


@app.get("/", response_model=HomeResponse)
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


@app.post("/ai/chat", response_model=ChatResponse)
def ai_chat(load: ChatRequest):
    prompt = load.prompt
    response = generate_response(prompt)
    return {"response": response}


@app.post("/strategy/ask", response_model=StrategyAnswerResponse)
def ask_strategy(request: StrategyQuestion):
    try:
        return answer_strategy_question(request.question)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while processing your strategy question.",
        )


@app.get("/player/{player_id}/analysis", response_model=PlayerAnalysisResponse)
def get_player_analysis(player_id: int, other_player_id: int | None = None):
    dataset = get_player_dataset()
    ranks = get_player_category_ranks(player_id, dataset=dataset)

    if ranks is None:
        raise HTTPException(status_code=404, detail="Player not found")

    if other_player_id is not None:
        if other_player_id == player_id:
            raise HTTPException(
                status_code=400,
                detail="Cannot compare a player with themselves",
            )

        if dataset.get_player_by_id(other_player_id) is None:
            raise HTTPException(
                status_code=404,
                detail="Comparison player not found",
            )

    message = analyze_player(player_id, other_player_id, dataset=dataset)

    result = {
        "player_id": player_id,
        "category_ranks": ranks,
        "compared_with": other_player_id,
        "analysis": message,
    }

    return result


@app.get("/player/{player_id}/ranks", response_model=PlayerRanksResponse)
def get_player_ranks(player_id: int):
    ranks = get_player_category_ranks(player_id)

    if ranks is None:
        raise HTTPException(status_code=404, detail="Player not found")

    return {"player_id": player_id, "category_ranks": ranks}


@app.post("/roster/analyze", response_model=RosterAnalysisResponse)
def analyze_roster_endpoint(request: RosterRequest):
    try:
        return analyze_roster(request.player_ids)
    except UnknownRosterPlayerError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/trade/analyze", response_model=TradeAnalysisResponse)
def analyze_trade_endpoint(request: TradeRequest):
    try:
        dataset = get_player_dataset()
        result = calculate_trade(
            roster_player_ids=request.roster_player_ids,
            outgoing_player_ids=request.outgoing_player_ids,
            incoming_player_ids=request.incoming_player_ids,
            dataset=dataset,
        )

        ai_analysis = generate_trade_analysis(result, dataset=dataset)

        return {
            "analysis": result,
            "ai_analysis": ai_analysis,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while analyzing the trade.",
        )
