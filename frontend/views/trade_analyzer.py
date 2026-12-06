import requests
import streamlit as st

from services.player_api import API_BASE_URL, load_players


def render_trade_analyzer() -> None:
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
