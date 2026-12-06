from types import SimpleNamespace
from unittest.mock import Mock

from backend.services import ai_service


def test_trade_analysis_summarizes_changes_without_ollama(monkeypatch):
    chat = Mock()
    monkeypatch.setattr(ai_service, "chat", chat)

    monkeypatch.setattr(
        ai_service.player_service,
        "get_player_by_id",
        lambda player_id: SimpleNamespace(name=f"Player {player_id}"),
    )

    trade_result = {
        "outgoing_player_ids": [1],
        "incoming_player_ids": [2],
        "changes": {"rebounds": 1.0, "blocks": -0.5, "assists": 0.01},
    }

    result = ai_service.generate_trade_analysis(trade_result)

    assert result == (
        "### Trade Overview\n"
        "**Outgoing:** Player 1\n\n"
        "**Incoming:** Player 2\n\n"
        "Improved: **1** · Declined: **1** · Approximately unchanged: **1**\n\n"
        "**Takeaway:** The roster improves Rebounds but takes its biggest losses in Blocks.\n\n"
        "**Biggest gain:** Rebounds (+1.000)\n\n"
        "**Biggest loss:** Blocks (-0.500)\n\n"
        "### Category Improvements\n- Rebounds (+1.000)\n\n"
        "### Category Declines\n- Blocks (-0.500)"
    )
    chat.assert_not_called()
