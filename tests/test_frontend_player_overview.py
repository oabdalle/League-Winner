from pathlib import Path
from unittest.mock import Mock

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest


@pytest.fixture(autouse=True)
def clear_player_cache():
    st.cache_data.clear()
    yield
    st.cache_data.clear()


def test_player_comparison_reuses_summary_and_keeps_separate_ids(monkeypatch):
    frontend = Path(__file__).resolve().parents[1] / "frontend"
    players = {
        player_id: {
            "id": player_id,
            "name": "Jordan <Lee>",
            "team": "TEST",
            "games_played": 30 + player_id,
            "points": 10 + player_id,
            "rebounds": 3,
            "assists": 2,
            "steals": 1,
            "blocks": 0,
            "threes_made": 2,
        }
        for player_id in (1, 2)
    }

    def get(url, *, timeout, params=None):
        path = url.removeprefix("http://127.0.0.1:8000")
        if path == "/players":
            data = list(players.values())
        elif path.endswith("/analysis"):
            data = {"analysis": f"Compared against ID {params['other_player_id']}."}
        else:
            player_id = int(path.split("/")[2])
            data = {"category_ranks": {"points": player_id}} if path.endswith("/ranks") else players[player_id]
        return Mock(**{"json.return_value": data})

    request = Mock(side_effect=get)
    monkeypatch.setattr("requests.get", request)
    app = AppTest.from_file(str(frontend / "app.py")).run()
    assert app.selectbox[0].options == [
        "Jordan <Lee> (TEST) — ID 1",
        "Jordan <Lee> (TEST) — ID 2",
    ]

    app.selectbox[0].select(1).run()
    app.checkbox(key="compare_player_toggle").check().run()
    assert app.selectbox(key="compare_player").options == ["Jordan <Lee> (TEST) — ID 2"]
    app.selectbox(key="compare_player").select(2).run()
    next(button for button in app.button if button.label == "Generate AI Analysis").click().run()

    assert not app.exception
    markdown = [item.value for item in app.markdown]
    cards = [item for item in markdown if '<div class="lw-player-card">' in item]
    assert len(cards) == 2
    assert all("Jordan &lt;Lee&gt;" in card for card in cards)
    assert "Games Played: 31" in cards[0]
    assert "Games Played: 32" in cards[1]
    assert sum('<div class="lw-stat-card">' in item for item in markdown) == 12
    assert "Compared against ID 2." in markdown
    request.assert_called_with(
        "http://127.0.0.1:8000/player/1/analysis",
        params={"other_player_id": 2},
        timeout=300,
    )
