import requests
import streamlit as st

from components.player_picker import build_player_labels
from components.roster_dashboard import display_roster_dashboard
from services.player_api import API_BASE_URL, load_players


def render_roster_composition() -> None:
    st.header("Roster Composition")

    st.write(
        "Select 12–15 NBA players to form your roster to analyze "
        "your fantasy team's nine-category balance."
    )

    try:
        player_labels = build_player_labels(load_players())

        selected_player_ids = st.multiselect(
            "Select your fantasy roster",
            options=list(player_labels),
            format_func=player_labels.__getitem__,
            max_selections=15,
            placeholder="Search NBA players...",
        )

        roster_count = len(selected_player_ids)

        st.write(f"Players selected: {roster_count}/15")

        if roster_count < 12:
            st.info(
                f"Select {12 - roster_count} more players " "to analyze your roster."
            )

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
