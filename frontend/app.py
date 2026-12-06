import streamlit as st
import requests

from frontend.services.strategy_api import ask_strategy
from components.roster_dashboard import display_roster_dashboard

st.set_page_config(page_title="LeagueWinner", page_icon="🏀", layout="wide")

st.title("🏀 LeagueWinner")
st.subheader("AI Analysis to Help You Win Your League!")

st.write(
    "Analyze NBA players and explore their nine-category rankings and performance."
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

            st.subheader(player_data["name"])
            st.write(f"Team: {player_data['team']}")
            st.write(f"Games Played: {player_data['games_played']}")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Points", player_data["points"])
                st.metric("Rebounds", player_data["rebounds"])

            with col2:
                st.metric("Assists", player_data["assists"])
                st.metric("Steals", player_data["steals"])

            with col3:
                st.metric("Blocks", player_data["blocks"])
                st.metric("3-Pointers Made", player_data["threes_made"])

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

            st.dataframe(
                ranking_rows,
                hide_index=True,
                use_container_width=True,
            )

            st.caption(
                "Rankings are based on 569 NBA players from the "
                "2024–25 regular season. Rank 1 is best."
            )

            compare_player_id = None
            compare_label = None

            if st.toggle("Compare with another player"):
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
                    st.subheader(compare_data["name"])
                    st.write(f"Team: {compare_data['team']}")
                    st.write(f"Games Played: {compare_data['games_played']}")

                    cmp_col1, cmp_col2, cmp_col3 = st.columns(3)

                    with cmp_col1:
                        st.metric("Points", compare_data["points"])
                        st.metric("Rebounds", compare_data["rebounds"])

                    with cmp_col2:
                        st.metric("Assists", compare_data["assists"])
                        st.metric("Steals", compare_data["steals"])

                    with cmp_col3:
                        st.metric("Blocks", compare_data["blocks"])
                        st.metric("3-Pointers Made", compare_data["threes_made"])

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

                    st.dataframe(
                        rank_rows,
                        hide_index=True,
                        use_container_width=True,
                    )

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

        if st.button("Analyze Roster", disabled=roster_count < 12):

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

        if st.button(
            "Analyze Trade",
            type="primary",
            disabled=not trade_ready,
            key="analyze_trade",
        ):
            st.session_state.pop("trade_analysis", None)
            st.session_state.pop("trade_ai_analysis", None)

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

                    response_data = response.json()

                    st.session_state["trade_analysis"] = response_data["analysis"]

                    st.session_state["trade_ai_analysis"] = response_data["ai_analysis"]

                except requests.RequestException as error:
                    st.error(f"Unable to analyze trade: {error}")

        if "trade_analysis" in st.session_state:
            result = st.session_state["trade_analysis"]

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

            st.dataframe(
                trade_rows,
                hide_index=True,
                use_container_width=True,
            )

            st.caption(
                "Category scores use the same scoring as Roster Composition. "
                "Positive changes indicate improvement, including for turnovers."
            )

            if "trade_ai_analysis" in st.session_state:
                st.divider()
                st.subheader("LeagueWinner Trade Analysis")
                st.markdown(st.session_state["trade_ai_analysis"])

    except requests.RequestException as error:
        st.error(f"Unable to load players: {error}")
