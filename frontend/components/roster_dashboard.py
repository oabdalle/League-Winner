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

        if value is None:
            formatted_value = "N/A"
        elif category in {"fg_percentage", "ft_percentage"}:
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
        .mark_bar(cornerRadiusEnd=3)
        .encode(
            x=alt.X("Z-Score:Q", title="Z-Score", axis=alt.Axis(tickCount=7)),
            y=alt.Y("Category:N", sort=rankings_df["Category"].tolist(), title=None),
            color=alt.condition(
                alt.datum["Z-Score"] < 0,
                alt.value("#c51d3a"),
                alt.value("#2563a6"),
            ),
            tooltip=["Rank", "Category", "Z-Score", "Classification"],
        )
        .properties(padding={"left": 12, "right": 12, "top": 12, "bottom": 12})
        .configure(background="#ffffff")
        .configure_view(stroke=None)
        .configure_axis(
            labelColor="#17243a",
            titleColor="#17243a",
            gridColor="#e8f0fb",
            domainColor="#cbd5e1",
            tickColor="#cbd5e1",
        )
    )

    st.altair_chart(chart, width="stretch", theme=None)

    st.dataframe(rankings_df, hide_index=True, width="stretch")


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


def render_roster_profile(result: dict):

    st.subheader("Roster Availability & Playing Time")

    profile = result["roster_profile"]

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Flagged Players", f"{profile['flagged_count']}/{profile['roster_size']}"
        )

    with col2:
        st.metric("Limited Games Played", profile["low_games_count"])

    with col3:
        st.metric("Limited Playing Time", profile["low_minutes_count"])

    if profile["high_risk"]:
        st.warning(
            "Multiple roster spots have historical "
            "playing-time or availability concerns."
        )

    flagged_players = profile["flagged_players"]

    if not flagged_players:
        st.success(
            "No players were flagged for limited " "games played or playing time."
        )
        return

    concern_labels = {
        "limited_availability": "Low Games Played",
        "limited_playing_time": "Low Minutes",
    }

    rows = []

    for player in flagged_players:
        rows.append(
            {
                "Player": player["player_name"],
                "Games Played": player["games_played"],
                "Minutes/Game": player["minutes"],
                "Concern": ", ".join(
                    concern_labels[concern] for concern in player["concerns"]
                ),
            }
        )

    profile_df = pd.DataFrame(rows)

    profile_df = profile_df.sort_values(by="Minutes/Game")

    st.dataframe(profile_df, hide_index=True, width="stretch")

    st.caption(
        "Based on 2024–25 NBA statistics. "
        "Low games played does not necessarily indicate "
        "injury, and low minutes do not automatically "
        "mean a player should be dropped."
    )


def render_strategy_options(result: dict):

    st.subheader("Strategic Options")

    plan = result["strategy_plan"]

    primary = plan["primary_weakness"]
    severity = plan["severity"]
    protected = plan["protect"]
    options = plan["options"]

    st.write(f"**Primary concern:** {primary} " f"({severity.title()})")

    if protected:
        st.write("**Categories to protect:** " + ", ".join(protected))

    for index, option in enumerate(options, start=1):

        with st.container(border=True, key=f"roster-option-{option['id']}"):
            st.markdown(f"**Option {index}: {option['title']}**")

            st.write(option["action"])


def render_ai_analysis(result: dict):

    st.subheader("LeagueWinner AI Insights")

    st.caption(
        "AI-generated interpretation of roster construction, "
        "category trade-offs, and strategic options."
    )

    st.markdown(result["analysis"])


def display_roster_dashboard(result: dict):
    with st.container(key="roster-dashboard"):
        render_roster_stats(result)

        st.divider()

        render_category_rankings(result)

        st.divider()

        render_player_contributors(result)

        st.divider()

        render_roster_profile(result)

        st.divider()

        render_strategy_options(result)

        st.divider()

        render_ai_analysis(result)
