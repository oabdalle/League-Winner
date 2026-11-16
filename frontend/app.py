import streamlit as st
import requests

st.set_page_config(page_title="LeagueWinner", page_icon="🏀", layout="wide")

st.title("🏀 LeagueWinner")
st.subheader("AI Analysis to Help You Win Your League!")

st.write(
    "Analyze NBA players, explore their nine-category rankings, " " and performance"
)

API_BASE_URL = "http://127.0.0.1:8000"


@st.cache_data
def load_players():
    response = requests.get(f"{API_BASE_URL}/players", timeout=10)
    response.raise_for_status()
    return response.json()


player_tab, roster_tab = st.tabs(["Player Overview", "Roster Composition"])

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

            response = requests.get(f"{API_BASE_URL}/player/{player_id}", timeout=10)
            response.raise_for_status()

            player_data = response.json()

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

            ranks_response = requests.get(
                f"{API_BASE_URL}/player/{player_id}/ranks", timeout=10
            )
            ranks_response.raise_for_status()

            category_ranks = ranks_response.json()["category_ranks"]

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
                {"Category": category_labels[category], "Rank": rank}
                for category, rank in category_ranks.items()
            ]

            st.dataframe(ranking_rows, hide_index=True, use_container_width=True)

            st.caption(
                "Rankings are based on 569 NBA players from the "
                "2024–25 regular season. Rank 1 is best."
            )

            st.divider()
            st.subheader("AI Fantasy Analysis")

            if st.button("Generate AI Analysis", type="primary"):
                with st.spinner("Analyzing player performance..."):
                    try:
                        analysis_response = requests.get(
                            f"{API_BASE_URL}/player/{player_id}/analysis", timeout=180
                        )
                        analysis_response.raise_for_status()

                        analysis_data = analysis_response.json()

                        st.markdown(analysis_data["analysis"])

                    except requests.RequestException as error:
                        st.error(f"Unable to generate analysis: {error}")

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

        st.divider()

        if st.button("Analyze Roster", disabled=roster_count < 12):
            with st.spinner("Analyzing roster composition..."):
                try:
                    analysis_response = requests.post(
                        f"{API_BASE_URL}/roster/analyze",
                        json={"player_ids": selected_player_ids},
                        timeout=180,
                    )
                    analysis_response.raise_for_status()

                    analysis_text = analysis_response.json()["analysis"]

                    st.session_state["roster_analysis"] = analysis_text

                except requests.RequestException as error:
                    st.error(f"Unable to generate roster analysis: {error}")

        if "roster_analysis" in st.session_state:
            st.subheader("AI Roster Analysis")
            st.markdown(st.session_state["roster_analysis"])

    except requests.exceptions.RequestException as error:
        st.error(f"Error: {error}")
