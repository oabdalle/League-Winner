from collections.abc import Iterable, Mapping


def format_trade_summary(
    changes: Mapping[str, float],
    outgoing_names: Iterable[str],
    incoming_names: Iterable[str],
) -> str:
    """Summarize the calculated category changes shown in the trade table."""
    category_labels = {
        "points": "Points",
        "rebounds": "Rebounds",
        "assists": "Assists",
        "steals": "Steals",
        "blocks": "Blocks",
        "threes_made": "3-Pointers Made",
        "fg_percentage": "Field Goal Percentage",
        "ft_percentage": "Free Throw Percentage",
        "turnovers": "Turnovers",
    }

    threshold = 0.01
    ranked_changes = sorted(
        changes.items(),
        key=lambda item: abs(item[1]),
        reverse=True,
    )
    improvements = [
        (category_labels.get(category, category), change)
        for category, change in ranked_changes
        if change > threshold
    ]
    declines = [
        (category_labels.get(category, category), change)
        for category, change in ranked_changes
        if change < -threshold
    ]
    unchanged = len(ranked_changes) - len(improvements) - len(declines)

    overview = (
        f"Improved: **{len(improvements)}** · "
        f"Declined: **{len(declines)}** · "
        f"Approximately unchanged: **{unchanged}**"
    )

    takeaway_parts = []

    if improvements:
        gained = ", ".join(label for label, _ in improvements)
        takeaway_parts.append(f"improves {gained}")

    if declines:
        lost = ", ".join(label for label, _ in declines[:3])
        takeaway_parts.append(f"takes its biggest losses in {lost}")

    if takeaway_parts:
        takeaway = f"The roster {' but '.join(takeaway_parts)}."
    else:
        takeaway = "The trade produces no meaningful category changes."

    overview += f"\n\n**Takeaway:** {takeaway}"

    if improvements:
        label, change = improvements[0]
        overview += f"\n\n**Biggest gain:** {label} ({change:+.3f})"
    if declines:
        label, change = declines[0]
        overview += f"\n\n**Biggest loss:** {label} ({change:+.3f})"

    def format_category_changes(changes: list[tuple[str, float]]) -> str:
        return "\n".join(f"- {label} ({change:+.3f})" for label, change in changes)

    improvements_text = format_category_changes(improvements)
    declines_text = format_category_changes(declines)

    return "\n\n".join(
        [
            "### Trade Overview\n"
            f"**Outgoing:** {', '.join(outgoing_names)}\n\n"
            f"**Incoming:** {', '.join(incoming_names)}\n\n"
            f"{overview}",
            "### Category Improvements\n"
            + (improvements_text or "No meaningful improvements."),
            "### Category Declines\n" + (declines_text or "No meaningful declines."),
        ]
    )
