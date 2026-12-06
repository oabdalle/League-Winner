from pathlib import Path
from textwrap import dedent

import streamlit as st

from views.player_overview import render_player_overview
from views.roster_composition import render_roster_composition
from views.ask_leaguewinner import render_ask_leaguewinner
from views.trade_analyzer import render_trade_analyzer


st.set_page_config(page_title="LeagueWinner", page_icon="🏀", layout="wide")


stylesheet = Path(__file__).with_name("styles.css").read_text(encoding="utf-8")

banner = dedent(
    """\
    <div class="lw-banner">
        <div class="lw-brand">
            <div class="lw-brand-mark">🏀</div>
            <div>
                <div class="lw-brand-name">LeagueWinner</div>
                <div class="lw-brand-tag">Fantasy Basketball Analytics</div>
            </div>
        </div>
    </div>
    """
)

st.markdown(
    f"<style>\n{stylesheet}</style>\n{banner}",
    unsafe_allow_html=True,
)

player_tab, roster_tab, ask_tab, trade_tab = st.tabs(
    [
        "Player Overview",
        "Roster Composition",
        "Ask LeagueWinner",
        "Trade Analyzer",
    ]
)

with player_tab:
    render_player_overview()

with roster_tab:
    render_roster_composition()

with ask_tab:
    render_ask_leaguewinner()

with trade_tab:
    render_trade_analyzer()
