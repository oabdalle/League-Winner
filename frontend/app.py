import streamlit as st

from views.player_overview import render_player_overview
from views.roster_composition import render_roster_composition
from views.ask_leaguewinner import render_ask_leaguewinner
from views.trade_analyzer import render_trade_analyzer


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
