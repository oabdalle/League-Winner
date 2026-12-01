import streamlit as st
import pandas as pd

CATEGORY_LABELS = {
    "points": "Points",
    "rebounds": "Rebounds",
    "assists": "Assists",
    "steals": "Steals",
    "blocks": "Blocks",
    "threes_made": "3-Pointers",
    "turnovers": "Turnovers",
    "fg_percentage": "FG%",
    "ft_percentage": "FT%",
}


def render_roster_stats(result: dict):

    st.subheader("Roster Statistics")

    roster_stats = result["roster_stats"]

    categories = [
        "points",
        "rebounds",
        "assists",
        "steals",
        "blocks",
        "threes_made",
        "turnovers",
        "fg_percentage",
        "ft_percentage",
    ]

    columns = st.columns(3)

    for index, category in enumerate(categories):

        value = roster_stats[category]
        label = CATEGORY_LABELS[category]

        if category in {"fg_percentage", "ft_percentage"}:
            formatted_value = f"{value:.2f}%"
        else:
            formatted_value = f"{value:.1f}"

        with columns[index % 3]:
            st.metric(
                label=label,
                value=formatted_value,
            )
