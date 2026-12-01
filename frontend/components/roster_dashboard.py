import streamlit as st
import pandas as pd
import altair as alt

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

    ranked_categories = sorted(diagnostics.items(), key=lambda item: item[1]["rank"])

    rows = []

    for category, data in ranked_categories:
        rows.append(
            {
                "Rank": data["rank"],
                "Category": CATEGORY_LABELS[category],
                "Z-Score": round(data["score"], 3),
                "Classification": classifications[category].title(),
            }
        )

    rankings_df = pd.DataFrame(rows)

    chart = (
        alt.Chart(rankings_df)
        .mark_bar()
        .encode(
            x=alt.X("Z-Score:Q", title="Z-Score"),
            y=alt.Y("Category:N", sort=rankings_df["Category"].tolist(), title=None),
            tooltip=["Rank", "Category", "Z-Score", "Classification"],
        )
    )

    st.altair_chart(chart, use_container_width=True)

    st.dataframe(rankings_df, hide_index=True, use_container_width=True)


def render_player_contributors(result: dict):

    st.subheader("Player Contributions")

    diagnostics = result["roster_diagnostics"]

    ranked_categories = sorted(
        diagnostics.items(),
        key=lambda item: item[1]["rank"],
    )

    for category, data in ranked_categories:

        label = CATEGORY_LABELS[category]
        rank = data["rank"]
        score = data["score"]

        title = f"#{rank} {label} | {score:+.3f}"

        with st.expander(title):

            left, right = st.columns(2)

            with left:
                st.markdown("**Top 3 Contributors**")

                for player in data["top_contributors"]:
                    name = player["player_name"]
                    value = player["category_score"]

                    st.write(f"{name}: {value:+.3f}")

            with right:
                st.markdown("**Bottom 3 Contributors**")

                for player in data["bottom_contributors"]:
                    name = player["player_name"]
                    value = player["category_score"]

                    st.write(f"{name}: {value:+.3f}")


def render_ai_analysis(result: dict):

    st.subheader("LeagueWinner AI Analysis")

    st.markdown(result["analysis"])

    st.caption(
        "AI-generated strategy analysis. "
        "Refer to the calculated statistics above "
        "for exact rankings and contributions."
    )


def display_roster_dashboard(result: dict):

    render_roster_stats(result)

    st.divider()

    render_category_rankings(result)

    st.divider()

    render_player_contributors(result)

    st.divider()

    render_ai_analysis(result)
