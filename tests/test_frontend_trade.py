from pathlib import Path
from unittest.mock import Mock

from streamlit.testing.v1 import AppTest


def test_trade_results_follow_submitted_players(monkeypatch):
    frontend = Path(__file__).resolve().parents[1] / "frontend"
    monkeypatch.syspath_prepend(str(frontend))

    players = Mock()
    players.json.return_value = [
        {"id": player_id, "name": f"Player {player_id}", "team": "TEST"}
        for player_id in range(1, 15)
    ]
    monkeypatch.setattr("requests.get", Mock(return_value=players))

    category_scores = dict.fromkeys(
        (
            "points",
            "rebounds",
            "assists",
            "steals",
            "blocks",
            "threes_made",
            "fg_percentage",
            "ft_percentage",
            "turnovers",
        ),
        0.0,
    )

    def analyze_trade(url, *, json, timeout):
        incoming_id = json["incoming_player_ids"][0]
        response = Mock()
        response.json.return_value = {
            "analysis": {
                "before": category_scores,
                "after": category_scores,
                "changes": category_scores,
            },
            "ai_analysis": f"Summary for Player {incoming_id}.",
        }
        return response

    monkeypatch.setattr("requests.post", analyze_trade)
    app = AppTest.from_file(str(frontend / "app.py")).run()
    app.multiselect(key="trade_roster").set_value(
        [f"Player {player_id} (TEST)" for player_id in range(1, 13)]
    ).run()
    app.multiselect(key="trade_outgoing").set_value(["Player 1 (TEST)"]).run()
    app.multiselect(key="trade_incoming").set_value(["Player 13 (TEST)"]).run()
    app.button(key="analyze_trade").click().run()
    assert "Summary for Player 13." in [item.value for item in app.markdown]

    app.multiselect(key="trade_incoming").set_value(["Player 14 (TEST)"]).run()
    assert "Trade Results" not in [item.value for item in app.subheader]
    assert "Summary for Player 13." not in [item.value for item in app.markdown]

    app.button(key="analyze_trade").click().run()
    assert not app.exception
    assert "Summary for Player 14." in [item.value for item in app.markdown]
