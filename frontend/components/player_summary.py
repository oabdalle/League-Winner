from collections.abc import Mapping
from html import escape

import streamlit as st


STAT_FIELDS = (
    ("PTS", "points"),
    ("REB", "rebounds"),
    ("AST", "assists"),
    ("STL", "steals"),
    ("BLK", "blocks"),
    ("3PM", "threes_made"),
)


def render_player_summary(player: Mapping[str, object]) -> None:
    name = escape(str(player["name"]))
    team = escape(str(player["team"]))
    games_played = escape(str(player["games_played"]))
    st.markdown(
        f"""
        <div class="lw-player-card">
            <div class="lw-player-name">{name}</div>
            <div class="lw-player-team">{team}</div>
            <div class="lw-player-games">Games Played: {games_played}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    columns = st.columns(len(STAT_FIELDS))
    for column, (label, key) in zip(columns, STAT_FIELDS):
        value = escape(str(player[key]))
        with column:
            st.markdown(
                '<div class="lw-stat-card">'
                f'<span class="lw-stat-label">{label}</span>'
                f'<span class="lw-stat-value">{value}</span>'
                '</div>',
                unsafe_allow_html=True,
            )
