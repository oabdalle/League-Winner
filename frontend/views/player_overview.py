from html import escape

import requests
import streamlit as st

from services.player_api import API_BASE_URL, load_player, load_players, load_ranks


def render_player_overview() -> None:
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
