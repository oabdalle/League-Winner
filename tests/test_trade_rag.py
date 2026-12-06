from backend.services.rag_service import analyze_trade_strategy
from backend.services.player_service import get_all_players
from backend.services.trade_service import analyze_trade


def test_trade_rag_returns_strategy_analysis(requires_strategy_index):
    players = get_all_players()
    player_ids = [player.id for player in players]

    trade_result = analyze_trade(
        roster_player_ids=player_ids[:12],
        outgoing_player_ids=[player_ids[0]],
        incoming_player_ids=[player_ids[12]],
    )

    result = analyze_trade_strategy(trade_result)

    assert isinstance(result["answer"], str)
    assert len(result["answer"]) > 0
    assert isinstance(result["sources"], list)
    assert isinstance(result["has_context"], bool)

    if result["has_context"]:
        assert len(result["sources"]) > 0
