import streamlit as st
import requests
from html import escape

from frontend.services.strategy_api import ask_strategy
from components.roster_dashboard import display_roster_dashboard

st.set_page_config(page_title="LeagueWinner", page_icon="🏀", layout="wide")


st.markdown(
    """
    <style>
    :root {
        --lw-navy: #082b59;
        --lw-blue: #123f78;
        --lw-red: #d7193f;
        --lw-ink: #17243a;
        --lw-muted: #64748b;
        --lw-border: #dce3ec;
        --lw-panel: #ffffff;
        --lw-page: #f3f6fa;
    }

    .stApp { background: var(--lw-page); color: var(--lw-ink); }
    [data-testid="stHeader"] { background: transparent; }
    [data-testid="stToolbar"] { right: 1rem; }
    .block-container { max-width: 1320px; padding-top: 1rem; padding-bottom: 2.5rem; }

    .lw-banner {
        position: relative;
        overflow: hidden;
        display: flex;
        align-items: center;
        min-height: 76px;
        padding: 15px 24px;
        margin: 0 0 0.65rem 0;
        color: #fff;
        background: linear-gradient(112deg, #071f43 0%, #0b3973 76%, #102f5c 76%);
        border: 1px solid #244d7e;
        box-shadow: 0 3px 10px rgba(10, 35, 70, .16);
    }
    .lw-banner:after {
        content: "";
        position: absolute;
        top: 0; right: 0;
        width: 62px; height: 100%;
        background: var(--lw-red);
        clip-path: polygon(55% 0, 100% 0, 100% 100%, 0 100%);
    }
    .lw-brand { display: flex; align-items: center; gap: 12px; position: relative; z-index: 1; }
    .lw-brand-mark {
        display: grid; place-items: center;
        width: 38px; height: 42px;
        color: #fff; font-size: 23px;
        background: rgba(255,255,255,.12);
        border: 1px solid rgba(255,255,255,.35);
        border-radius: 5px;
    }
    .lw-brand-name { font-size: 1.45rem; line-height: 1; font-weight: 800; letter-spacing: -.04em; }
    .lw-brand-tag { margin-top: 5px; color: #cbd8e9; font-size: .72rem; letter-spacing: .08em; text-transform: uppercase; }

    div[data-testid="stTabs"] { margin-top: 0; }
    div[data-testid="stTabs"] [role="tablist"],
    div[data-testid="stTabs"] [data-baseweb="tab-list"] {
        display: flex !important;
        flex-wrap: wrap !important;
        align-items: stretch !important;
        gap: 8px !important;
        min-height: 54px !important;
        padding: 8px 10px !important;
        background: #082b59 !important;
        border-radius: 0 0 6px 6px !important;
        border-bottom: 4px solid #d7193f !important;
        visibility: visible !important;
        opacity: 1 !important;
    }
    div[data-testid="stTabs"] [role="tablist"] button,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button,
    div[data-testid="stTabs"] button[data-baseweb="tab"] {
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        flex: 0 0 auto !important;
        min-width: max-content !important;
        min-height: 42px !important;
        padding: 10px 18px !important;
        margin: 0 !important;
        color: #102d52 !important;
        background: #e8f0fb !important;
        border: 1px solid #b9cbe2 !important;
        border-radius: 6px !important;
        font-size: 14px !important;
        font-weight: 750 !important;
        line-height: 1.2 !important;
        opacity: 1 !important;
        visibility: visible !important;
        box-shadow: 0 1px 2px rgba(0,0,0,.12) !important;
    }
    div[data-testid="stTabs"] [role="tablist"] button *,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button *,
    div[data-testid="stTabs"] button[data-baseweb="tab"] * {
        color: inherit !important;
        opacity: 1 !important;
        visibility: visible !important;
    }
    div[data-testid="stTabs"] [role="tablist"] button:hover,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button:hover,
    div[data-testid="stTabs"] button[data-baseweb="tab"]:hover {
        color: #071f43 !important;
        background: #ffffff !important;
        border-color: #ffffff !important;
    }
    div[data-testid="stTabs"] [role="tablist"] button[aria-selected="true"],
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[aria-selected="true"],
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
        color: #ffffff !important;
        background: #2563a6 !important;
        border: 1px solid #8db8e8 !important;
        box-shadow: inset 0 -3px 0 #ffffff, 0 2px 5px rgba(0,0,0,.18) !important;
    }
    div[data-testid="stTabs"] [role="tablist"] button[aria-selected="true"] *,
    div[data-testid="stTabs"] [data-baseweb="tab-list"] button[aria-selected="true"] *,
    div[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] * {
        color: #ffffff !important;
    }
    div[data-testid="stTabs"] [data-baseweb="tab-highlight"],
    div[data-testid="stTabs"] [data-baseweb="tab-border"] {
        background: #d7193f !important;
    }


    h1, h2, h3 { color: var(--lw-ink); letter-spacing: -.025em; }
    h2 { margin-top: .25rem; margin-bottom: .25rem; }
    [data-testid="stCaptionContainer"] { color: var(--lw-muted); }
    div[data-testid="stSelectbox"] label,
    div[data-testid="stMultiSelect"] label,
    div[data-testid="stTextArea"] label { color: #34445b; font-weight: 650; }
    div[data-testid="stSelectbox"] [data-baseweb="select"],
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div,
    div[data-testid="stSelectbox"] [data-baseweb="select"] input {
        background-color: #ffffff !important;
        color: #17243a !important;
        border-color: #cbd5e1 !important;
    }
    div[data-testid="stSelectbox"] [data-baseweb="select"] {
        border: 1px solid #cbd5e1 !important;
        border-radius: 7px !important;
    }
    div[data-testid="stSelectbox"] [data-baseweb="select"] *,
    div[data-testid="stSelectbox"] input,
    div[data-testid="stSelectbox"] input::placeholder {
        color: #17243a !important;
        opacity: 1 !important;
    }
    div[data-testid="stSelectbox"] [data-baseweb="select"] svg {
        fill: #34445b !important;
        color: #34445b !important;
    }

    [data-baseweb="popover"],
    [data-baseweb="popover"] > div,
    [data-baseweb="menu"],
    [data-baseweb="menu"] ul,
    [role="listbox"],
    ul[role="listbox"] {
        background-color: #ffffff !important;
        color: #17243a !important;
        border-color: #d8dee8 !important;
    }
    [role="option"],
    [data-baseweb="menu"] li {
        background-color: #ffffff !important;
        color: #17243a !important;
    }
    [role="option"]:hover,
    [role="option"][aria-selected="true"],
    [data-baseweb="menu"] li:hover {
        background-color: #e8eef5 !important;
        color: #102b4c !important;
    }

    div[data-testid="stTable"] {
        background: #ffffff !important;
        border: 1px solid #d8dee8 !important;
        border-radius: 8px !important;
        overflow: hidden !important;
    }
    div[data-testid="stTable"] table {
        background: #ffffff !important;
        color: #17243a !important;
        border-collapse: collapse !important;
    }
    div[data-testid="stTable"] thead tr th {
        background: #082b59 !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        border-bottom: 3px solid #d7193f !important;
        border-right: 1px solid #64748b !important;
    }
    div[data-testid="stTable"] tbody tr td {
        background: #ffffff !important;
        color: #17243a !important;
        border-bottom: 1px solid #b8c6d8 !important;
        border-right: 1px solid #aabbd0 !important;
    }
    div[data-testid="stTable"] tbody tr:nth-child(even) td {
        background: #edf5fc !important;
    }
    div[data-testid="stTable"] tr > :last-child {
        border-right: none !important;
    }
    div[data-testid="stButton"] button {
        border-radius: 7px;
        font-weight: 650;
        border-color: #b8c6d8;
    }
    div[data-testid="stButton"] button[kind="primary"],
    div[data-testid="stButton"] button[data-testid="stBaseButton-primary"],
    button[data-testid="stBaseButton-primary"] {
        background: #123f78 !important;
        color: #ffffff !important;
        border: 1px solid #123f78 !important;
        border-radius: 7px !important;
        font-weight: 700 !important;
    }
    div[data-testid="stButton"] button[kind="primary"]:hover,
    div[data-testid="stButton"] button[data-testid="stBaseButton-primary"]:hover,
    button[data-testid="stBaseButton-primary"]:hover {
        background: #0b2f5b !important;
        color: #ffffff !important;
        border-color: #0b2f5b !important;
    }
    div[data-testid="stButton"] button[kind="primary"]:focus,
    div[data-testid="stButton"] button[data-testid="stBaseButton-primary"]:focus {
        box-shadow: 0 0 0 3px rgba(37, 99, 235, .22) !important;
    }
    div[data-testid="stMetric"] {
        background: #fff;
        border: 1px solid var(--lw-border);
        border-radius: 9px;
        padding: 12px 14px;
        box-shadow: 0 2px 7px rgba(15, 35, 65, .045);
    }
    .lw-stat-card {
        min-height: 86px;
        box-sizing: border-box;
        padding: 12px 14px;
        background: #ffffff;
        border: 1px solid #cbd8e8;
        border-top: 4px solid #2563a6;
        border-radius: 9px;
        box-shadow: 0 2px 7px rgba(15, 35, 65, .06);
    }
    .lw-stat-label {
        display: block;
        margin-bottom: 7px;
        color: #123f78 !important;
        font-size: .82rem;
        line-height: 1.2;
        font-weight: 850;
        letter-spacing: .045em;
    }
    .lw-stat-value {
        display: block;
        color: #14243d !important;
        font-size: 1.45rem;
        line-height: 1.2;
        font-weight: 850;
    }
    div[data-testid="stMetricValue"] { color: #14243d; font-size: 1.45rem; font-weight: 800; }

    [data-testid="stCheckbox"] label:has(input[type="checkbox"]:not(:checked)) > div:first-of-type,
    [data-testid="stCheckbox"] label:has(input[type="checkbox"]:not(:checked)) > span:first-of-type,
    [data-testid="stCheckbox"] input[type="checkbox"]:not(:checked) + div,
    [data-testid="stCheckbox"] input[type="checkbox"]:not(:checked) + span,
    [data-testid="stCheckbox"] [data-baseweb="checkbox"]:has(input:not(:checked)) > div:first-of-type {
        background: #0b2b55 !important;
        border-color: #0b2b55 !important;
        box-shadow: none !important;
    }
    [data-testid="stCheckbox"] label:has(input:checked) > div:first-of-type {
        background-color: #123f78 !important;
        border-color: #082b59 !important;
    }
    [data-testid="stCheckbox"] svg {
        color: #ffffff !important;
        fill: #ffffff !important;
    }

    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [data-baseweb="select"],
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [data-baseweb="select"] div,
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [data-baseweb="select"] input,
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [role="combobox"] {
        background: #ffffff !important;
        color: #17243a !important;
        -webkit-text-fill-color: #17243a !important;
    }
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [data-baseweb="select"] svg {
        color: #34445b !important;
        fill: #34445b !important;
    }
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [data-baseweb="select"]:focus-within > div {
        background: #ffffff !important;
        border-color: #a5b8ce !important;
    }
    [data-testid="stTextArea"] [data-baseweb="textarea"],
    [data-testid="stTextArea"] textarea {
        background: #ffffff !important;
        color: #17243a !important;
        -webkit-text-fill-color: #17243a !important;
        border-color: #a5b8ce !important;
    }
    [data-testid="stTextArea"] textarea::placeholder {
        color: #64748b !important;
        -webkit-text-fill-color: #64748b !important;
    }
    [data-testid="stMultiSelect"] [data-baseweb="tag"] {
        background: #e8eef5 !important;
        color: #17243a !important;
    }
    div[data-testid="stSelectbox"] [data-baseweb="select"],
    div[data-testid="stMultiSelect"] [data-baseweb="select"],
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div,
    div[data-testid="stMultiSelect"] [data-baseweb="select"] > div,
    div[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
    div[data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
        background: #0b2b55 !important;
        border-color: #0b2b55 !important;
    }
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [data-baseweb="select"] > div > :first-child {
        background: #ffffff !important;
        color: #17243a !important;
    }
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [data-baseweb="select"] > div > :not(:first-child),
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [data-baseweb="select"] > div > :not(:first-child) * {
        background: #0b2b55 !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
        fill: #ffffff !important;
    }

    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [role="group"]:has(> button[aria-haspopup="listbox"]) {
        background: #0B2B55 !important;
        border-color: #0B2B55 !important;
    }
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) button[aria-haspopup="listbox"],
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) button[aria-label="Open"],
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) button[aria-label="Clear"] {
        background: #0B2B55 !important;
        color: #ffffff !important;
    }
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) button[aria-haspopup="listbox"] svg {
        color: #ffffff !important;
        fill: currentColor !important;
    }
    :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) input[role="combobox"],
    [data-testid="stMultiSelectTagsContainer"] {
        background: #ffffff !important;
        color: #17243a !important;
    }
    </style>
    <div class="lw-banner">
        <div class="lw-brand">
            <div class="lw-brand-mark">🏀</div>
            <div>
                <div class="lw-brand-name">LeagueWinner</div>
                <div class="lw-brand-tag">Fantasy Basketball Analytics</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

API_BASE_URL = "http://127.0.0.1:8000"


@st.cache_data
def load_players():
    response = requests.get(f"{API_BASE_URL}/players", timeout=10)
    response.raise_for_status()
    return response.json()


@st.cache_data
def load_player(player_id):
    response = requests.get(f"{API_BASE_URL}/player/{player_id}", timeout=10)
    response.raise_for_status()
    return response.json()


@st.cache_data
def load_ranks(player_id):
    response = requests.get(f"{API_BASE_URL}/player/{player_id}/ranks", timeout=10)
    response.raise_for_status()
    return response.json()["category_ranks"]


player_tab, roster_tab, ask_tab, trade_tab = st.tabs(
    [
        "Player Overview",
        "Roster Composition",
        "Ask LeagueWinner",
        "Trade Analyzer",
    ]
)


with player_tab:
    try:
        st.header("Player Overview")
        st.caption("Analyze NBA players and their nine-category fantasy performance.")

        players = load_players()

        player_options = {
            f"{player['name']} ({player['team']})": player["id"] for player in players
        }

        selected_player = st.selectbox(
            "Select an NBA player",
            options=list(player_options.keys()),
            index=None,
            placeholder="Search for a Player...",
        )

        if selected_player:
            player_id = player_options[selected_player]

            player_data = load_player(player_id)

            safe_name = escape(str(player_data["name"]))
            safe_team = escape(str(player_data["team"]))
            st.markdown(
                f"""
                <div style="background:#fff;border:1px solid #dce3ec;border-left:5px solid #d7193f;border-radius:9px;padding:13px 17px;margin:.35rem 0 .85rem 0;box-shadow:0 2px 7px rgba(15,35,65,.045);">
                    <div style="font-size:1.12rem;font-weight:800;color:#17243a;">{safe_name}</div>
                    <div style="font-size:.8rem;font-weight:700;color:#c51d3a;margin-top:2px;">{safe_team}</div>
                    <div style="font-size:.76rem;color:#64748b;margin-top:7px;">Games Played: {player_data['games_played']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            stat_columns = st.columns(6)
            stat_items = [
                ("PTS", player_data["points"]),
                ("REB", player_data["rebounds"]),
                ("AST", player_data["assists"]),
                ("STL", player_data["steals"]),
                ("BLK", player_data["blocks"]),
                ("3PM", player_data["threes_made"]),
            ]
            for column, (label, value) in zip(stat_columns, stat_items):
                with column:
                    stat_html = f'<div class="lw-stat-card"><span class="lw-stat-label">{escape(str(label))}</span><span class="lw-stat-value">{escape(str(value))}</span></div>'
                    st.markdown(stat_html, unsafe_allow_html=True)

            st.divider()
            st.subheader("2024–25 Fantasy Category Rankings")

            category_ranks = load_ranks(player_id)

            category_labels = {
                "points": "Points",
                "rebounds": "Rebounds",
                "assists": "Assists",
                "steals": "Steals",
                "blocks": "Blocks",
                "threes_made": "3-Pointers Made",
                "fg_pct": "Field Goal %",
                "ft_pct": "Free Throw %",
                "turnovers": "Turnovers",
            }

            ranking_rows = [
                {"Category": label, "Rank": category_ranks[category]}
                for category, label in category_labels.items()
                if category in category_ranks
            ]

            st.table(ranking_rows)

            st.caption(
                "Rankings are based on 569 NBA players from the "
                "2024–25 regular season. Rank 1 is best."
            )

            compare_player_id = None
            compare_label = None

            if st.checkbox("Compare with another player", key="compare_player_toggle"):
                compare_player = st.selectbox(
                    "Compare with",
                    options=[
                        name for name in player_options if name != selected_player
                    ],
                    index=None,
                    placeholder="Search for a Player...",
                    key="compare_player",
                )

                if compare_player:
                    compare_player_id = player_options[compare_player]
                    compare_label = compare_player

                    compare_data = load_player(compare_player_id)
                    compare_ranks = load_ranks(compare_player_id)

                    st.divider()

                    compare_name = escape(str(compare_data["name"]))
                    compare_team = escape(str(compare_data["team"]))
                    st.markdown(
                        f"""
                        <div style="background:#fff;border:1px solid #dce3ec;border-left:5px solid #d7193f;border-radius:9px;padding:13px 17px;margin:.35rem 0 .85rem 0;box-shadow:0 2px 7px rgba(15,35,65,.045);">
                            <div style="font-size:1.12rem;font-weight:800;color:#17243a;">{compare_name}</div>
                            <div style="font-size:.8rem;font-weight:700;color:#c51d3a;margin-top:2px;">{compare_team}</div>
                            <div style="font-size:.76rem;color:#64748b;margin-top:7px;">Games Played: {compare_data['games_played']}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    compare_stat_items = [
                        ("PTS", compare_data["points"]),
                        ("REB", compare_data["rebounds"]),
                        ("AST", compare_data["assists"]),
                        ("STL", compare_data["steals"]),
                        ("BLK", compare_data["blocks"]),
                        ("3PM", compare_data["threes_made"]),
                    ]
                    compare_stat_columns = st.columns(6)
                    for column, (label, value) in zip(
                        compare_stat_columns, compare_stat_items
                    ):
                        with column:
                            compare_stat_html = (
                                f'<div class="lw-stat-card">'
                                f'<span class="lw-stat-label">{escape(str(label))}</span>'
                                f'<span class="lw-stat-value">{escape(str(value))}</span>'
                                f"</div>"
                            )
                            st.markdown(compare_stat_html, unsafe_allow_html=True)

                    st.markdown("**Category Ranks Comparison** (lower is better)")

                    wins = {selected_player: 0, compare_label: 0}
                    rank_rows = []

                    for category, label in category_labels.items():
                        rank = category_ranks.get(category)
                        other_rank = compare_ranks.get(category)

                        edge = "Unavailable"

                        if rank is not None and other_rank is not None:
                            if rank < other_rank:
                                edge = selected_player
                                wins[selected_player] += 1
                            elif other_rank < rank:
                                edge = compare_label
                                wins[compare_label] += 1
                            else:
                                edge = "Tie"

                        rank_rows.append(
                            {
                                "Category": label,
                                selected_player: rank,
                                compare_label: other_rank,
                                "Edge": edge,
                            }
                        )

                    st.table(rank_rows)

                    st.caption(
                        f"{selected_player} leads {wins[selected_player]} categories, "
                        f"{compare_label} leads {wins[compare_label]}."
                    )

            st.divider()
            st.subheader("AI Fantasy Analysis")

            if compare_player_id is not None:
                st.caption(
                    f"AI analysis will include a Comparison Overview vs {compare_label}."
                )
            else:
                st.caption("AI analysis will cover the selected player only.")

            params = {}

            if compare_player_id is not None:
                params["other_player_id"] = compare_player_id

            analysis_key = f"analysis::{player_id}::{compare_player_id}"

            if st.button("Generate AI Analysis", type="primary"):
                st.session_state.pop(analysis_key, None)

                with st.spinner("Analyzing player performance..."):
                    try:
                        analysis_response = requests.get(
                            f"{API_BASE_URL}/player/{player_id}/analysis",
                            params=params,
                            timeout=300,
                        )
                        analysis_response.raise_for_status()

                        analysis_data = analysis_response.json()

                        st.session_state[analysis_key] = analysis_data["analysis"]

                    except requests.RequestException as error:
                        st.error(f"Unable to generate analysis: {error}")

            if analysis_key in st.session_state:
                st.markdown(st.session_state[analysis_key])

    except requests.RequestException as error:
        st.error(f"Unable to connect to backend: {error}")


with roster_tab:
    st.header("Roster Composition")

    st.write(
        "Select 12–15 NBA players to form your roster to analyze "
        "your fantasy team's nine-category balance."
    )

    try:
        players = load_players()

        player_options = {
            f"{player['name']} ({player['team']})": player["id"] for player in players
        }

        selected_players = st.multiselect(
            "Select your fantasy roster",
            options=list(player_options.keys()),
            max_selections=15,
            placeholder="Search NBA players...",
        )

        roster_count = len(selected_players)

        st.write(f"Players selected: {roster_count}/15")

        if roster_count < 12:
            st.info(
                f"Select {12 - roster_count} more players " "to analyze your roster."
            )

        selected_player_ids = [
            player_options[player_label] for player_label in selected_players
        ]

        selected_roster_key = tuple(sorted(selected_player_ids))

        if (
            "roster_analysis_result" in st.session_state
            and st.session_state.get("analyzed_roster_ids") != selected_roster_key
        ):
            st.session_state.pop("roster_analysis_result", None)
            st.session_state.pop("analyzed_roster_ids", None)

        st.divider()

        if st.button("Analyze Roster", type="primary", disabled=roster_count < 12):

            st.session_state.pop("roster_analysis_result", None)

            with st.spinner("Analyzing roster composition..."):
                try:
                    analysis_response = requests.post(
                        f"{API_BASE_URL}/roster/analyze",
                        json={"player_ids": selected_player_ids},
                        timeout=180,
                    )

                    analysis_response.raise_for_status()

                    result = analysis_response.json()

                    st.session_state["roster_analysis_result"] = result
                    st.session_state["analyzed_roster_ids"] = selected_roster_key

                except requests.RequestException as error:
                    st.error(f"Unable to generate roster analysis: {error}")

        if "roster_analysis_result" in st.session_state:
            display_roster_dashboard(st.session_state["roster_analysis_result"])

    except requests.RequestException as error:
        st.error(f"Error: {error}")


with ask_tab:
    st.header("Ask LeagueWinner!")

    st.write(
        "Ask questions about fantasy basketball strategy, "
        "roster balancing, fantasy trades, drafting, and even punting."
    )

    question = st.text_area(
        "Your question",
        placeholder="Should I punt...",
        key="rag_question",
    )

    if st.button("Ask LeagueWinner", key="ask_rag", type="primary"):

        st.session_state.pop("rag_result", None)

        if not question.strip():
            st.warning("Please enter a question.")

        else:
            with st.spinner("Analyzing your question..."):
                try:
                    result = ask_strategy(question.strip())
                    st.session_state["rag_result"] = result

                except requests.RequestException as error:
                    st.error(f"Unable to connect to LeagueWinner: {error}")

                except (KeyError, ValueError) as error:
                    st.error(f"LeagueWinner returned an unexpected response: {error}")

    if "rag_result" in st.session_state:
        result = st.session_state["rag_result"]

        st.subheader("LeagueWinner Analysis")
        st.markdown(result["answer"])

        if result["has_context"] and result["sources"]:
            with st.expander("View Sources"):
                for source in result["sources"]:
                    st.write(f"**{source['title']}**")
                    st.caption(source["source"])

        elif not result["has_context"]:
            st.info(
                "This question is outside the strategy information "
                "currently available to LeagueWinner. Try asking about "
                "drafting, trades, category balance, percentages, or punting."
            )


with trade_tab:
    st.header("Trade Analyzer")

    st.write(
        "Build a proposed trade and see how it changes your "
        "roster's nine-category strengths."
    )

    try:
        players = load_players()

        player_options = {
            f"{player['name']} ({player['team']})": player["id"] for player in players
        }

        selected_roster = st.multiselect(
            "Select your current roster",
            options=list(player_options.keys()),
            max_selections=15,
            placeholder="Search NBA players...",
            key="trade_roster",
        )

        roster_count = len(selected_roster)

        st.write(f"Roster size: {roster_count}/15")

        if roster_count < 12:
            st.info(
                f"Select {12 - roster_count} more players " "to build a valid roster."
            )

        roster_ids = [player_options[player] for player in selected_roster]

        st.divider()
        st.subheader("Proposed Trade")

        outgoing_players = st.multiselect(
            "Players you are trading away",
            options=selected_roster,
            placeholder="Select outgoing players...",
            key="trade_outgoing",
        )

        available_incoming = [
            player for player in player_options if player not in selected_roster
        ]

        incoming_players = st.multiselect(
            "Players you are receiving",
            options=available_incoming,
            placeholder="Select incoming players...",
            key="trade_incoming",
        )

        outgoing_ids = [player_options[player] for player in outgoing_players]

        incoming_ids = [player_options[player] for player in incoming_players]

        updated_roster_size = roster_count - len(outgoing_ids) + len(incoming_ids)

        st.write(f"Roster size after trade: {updated_roster_size}")

        if outgoing_ids and incoming_ids and not 12 <= updated_roster_size <= 15:
            st.warning(
                "Your roster must contain between 12 and 15 players " "after the trade."
            )

        trade_ready = (
            12 <= roster_count <= 15
            and len(outgoing_ids) > 0
            and len(incoming_ids) > 0
            and 12 <= updated_roster_size <= 15
        )
        trade_key = (tuple(roster_ids), tuple(outgoing_ids), tuple(incoming_ids))

        if st.button(
            "Analyze Trade",
            type="primary",
            disabled=not trade_ready,
            key="analyze_trade",
        ):
            st.session_state.pop("trade_result", None)

            with st.spinner("Analyzing proposed trade..."):
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/trade/analyze",
                        json={
                            "roster_player_ids": roster_ids,
                            "outgoing_player_ids": outgoing_ids,
                            "incoming_player_ids": incoming_ids,
                        },
                        timeout=180,
                    )

                    response.raise_for_status()

                    st.session_state["trade_result"] = {
                        "inputs": trade_key,
                        "response": response.json(),
                    }

                except requests.RequestException as error:
                    st.error(f"Unable to analyze trade: {error}")

        saved_trade = st.session_state.get("trade_result")
        if saved_trade is not None and saved_trade["inputs"] == trade_key:
            response_data = saved_trade["response"]
            result = response_data["analysis"]

            st.divider()
            st.subheader("Trade Results")

            category_labels = {
                "points": "Points",
                "rebounds": "Rebounds",
                "assists": "Assists",
                "steals": "Steals",
                "blocks": "Blocks",
                "threes_made": "3-Pointers Made",
                "fg_percentage": "Field Goal %",
                "ft_percentage": "Free Throw %",
                "turnovers": "Turnovers",
            }

            trade_rows = []

            for category, label in category_labels.items():
                before = result["before"][category]
                after = result["after"][category]
                change = result["changes"][category]

                trade_rows.append(
                    {
                        "Category": label,
                        "Before": round(before, 3),
                        "After": round(after, 3),
                        "Change": round(change, 3),
                    }
                )

            st.table(trade_rows)

            st.caption(
                "Category scores use the same scoring as Roster Composition. "
                "Positive changes indicate improvement, including for turnovers."
            )

            st.divider()
            st.subheader("LeagueWinner Trade Analysis")
            st.markdown(response_data["ai_analysis"])

    except requests.RequestException as error:
        st.error(f"Unable to load players: {error}")
