from types import SimpleNamespace

from backend.services import ai_service


def test_trade_analysis_includes_retrieved_strategy(monkeypatch):
    monkeypatch.setattr(
        ai_service,
        "analyze_trade_strategy",
        lambda result: {
            "answer": "Strong rebound and block builds can support a punt-assist strategy.",
            "sources": [],
            "has_context": True,
        },
    )

    captured_prompt = {}

    def mock_generate_response(prompt):
        captured_prompt["prompt"] = prompt
        return "Mock trade assessment"

    monkeypatch.setattr(
        ai_service,
        "generate_response",
        mock_generate_response,
    )

    monkeypatch.setattr(
        ai_service.player_service,
        "get_player_by_id",
        lambda player_id: SimpleNamespace(name=f"Player {player_id}"),
    )

    trade_result = {
        "outgoing_player_ids": [1],
        "incoming_player_ids": [2],
        "before": {"rebounds": 1.0},
        "after": {"rebounds": 2.0},
        "changes": {"rebounds": 1.0},
    }

    result = ai_service.generate_trade_analysis(trade_result)

    assert result == "Mock trade assessment"
    assert "Strong rebound and block builds" in captured_prompt["prompt"]
    assert "Player 1" in captured_prompt["prompt"]
    assert "Player 2" in captured_prompt["prompt"]
