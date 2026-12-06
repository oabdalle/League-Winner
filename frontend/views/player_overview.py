import requests
import streamlit as st

from components.player_picker import build_player_labels
from components.player_summary import render_player_summary
from services.player_api import API_BASE_URL, load_player, load_players, load_ranks


def render_player_overview() -> None:
    try:
        st.header("Player Overview")
        st.caption("Analyze NBA players and their nine-category fantasy performance.")

        player_labels = build_player_labels(load_players())

        player_id = st.selectbox(
            "Select an NBA player",
            options=list(player_labels),
            format_func=player_labels.__getitem__,
            index=None,
            placeholder="Search for a Player...",
        )

        if player_id is not None:
            player_label = player_labels[player_id]
            player_data = load_player(player_id)

            render_player_summary(player_data)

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
                compare_player_id = st.selectbox(
                    "Compare with",
                    options=[
                        other_id for other_id in player_labels if other_id != player_id
                    ],
                    format_func=player_labels.__getitem__,
                    index=None,
                    placeholder="Search for a Player...",
                    key="compare_player",
                )

                if compare_player_id is not None:
                    compare_label = player_labels[compare_player_id]

                    compare_data = load_player(compare_player_id)
                    compare_ranks = load_ranks(compare_player_id)

                    st.divider()

                    render_player_summary(compare_data)

                    st.markdown("**Category Ranks Comparison** (lower is better)")

                    wins = {player_id: 0, compare_player_id: 0}
                    rank_rows = []

                    for category, label in category_labels.items():
                        rank = category_ranks.get(category)
                        other_rank = compare_ranks.get(category)

                        edge = "Unavailable"

                        if rank is not None and other_rank is not None:
                            if rank < other_rank:
                                edge = player_label
                                wins[player_id] += 1
                            elif other_rank < rank:
                                edge = compare_label
                                wins[compare_player_id] += 1
                            else:
                                edge = "Tie"

                        rank_rows.append(
                            {
                                "Category": label,
                                player_label: rank,
                                compare_label: other_rank,
                                "Edge": edge,
                            }
                        )

                    st.table(rank_rows)

                    st.caption(
                        f"{player_label} leads {wins[player_id]} categories, "
                        f"{compare_label} leads {wins[compare_player_id]}."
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
