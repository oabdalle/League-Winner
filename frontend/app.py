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

try:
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

        if st.toggle("Compare with another player"):
            compare_player = st.selectbox(
                "Compare with",
                options=[name for name in player_options if name != selected_player],
                index=None,
                placeholder="Search for a Player...",
                key="compare_player",
            )

            if compare_player:
                compare_id = player_options[compare_player]
                compare_data = load_player(compare_id)
                compare_ranks = load_ranks(compare_id)

                st.divider()
                st.subheader(compare_data["name"])
                st.write(f"Team: {compare_data['team']}")
                st.write(f"Games Played: {compare_data['games_played']}")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Points", compare_data["points"])
                    st.metric("Rebounds", compare_data["rebounds"])

                with col2:
                    st.metric("Assists", compare_data["assists"])
                    st.metric("Steals", compare_data["steals"])

                with col3:
                    st.metric("Blocks", compare_data["blocks"])
                    st.metric("3-Pointers Made", compare_data["threes_made"])

                st.markdown("**Category Ranks Comparison** (lower is better)")
                wins = {selected_player: 0, compare_player: 0}
                rank_rows = []

                for category, rank in category_ranks.items():
                    other_rank = compare_ranks.get(category)
                    edge = "Tie"
                    if other_rank is not None and rank != other_rank:
                        edge = selected_player if rank < other_rank else compare_player
                        wins[edge] += 1

                    rank_rows.append(
                        {
                            "Category": category_labels.get(category, category),
                            selected_player: rank,
                            compare_player: other_rank,
                            "Edge": edge,
                        }
                    )

                st.dataframe(rank_rows, hide_index=True, use_container_width=True)
                st.caption(
                    f"{selected_player} leads {wins[selected_player]} categories, "
                    f"{compare_player} leads {wins[compare_player]}."
                )

            st.divider()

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
