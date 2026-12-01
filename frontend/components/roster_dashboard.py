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


def render_category_rankings(result: dict):

    st.subheader("Nine-Category Rankings")

    diagnostics = result["roster_diagnostics"]
    classifications = result["category_classifications"]

    ranked_categories = sorted(
        diagnostics.items(),
        key=lambda item: item[1]["rank"],
    )

    rows = []

    for category, data in ranked_categories:

        rows.append(
            {
                "Rank": data["rank"],
                "Category": CATEGORY_LABELS[category],
                "Z-Score": round(data["score"], 3),
                "Classification": classifications[category],
            }
        )

    rankings_df = pd.DataFrame(rows)

    st.bar_chart(rankings_df.set_index("Category")[["Z-Score"]])

    st.dataframe(
        rankings_df,
        hide_index=True,
        use_container_width=True,
    )
