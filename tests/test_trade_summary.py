from backend.services.trade_summary import format_trade_summary


def test_trade_summary_formats_category_changes():
    result = format_trade_summary(
        {"rebounds": 1.0, "blocks": -0.5, "assists": 0.01},
        ["Player 1"],
        ["Player 2"],
    )

    assert result == (
        "### Trade Overview\n"
        "**Outgoing:** Player 1\n\n"
        "**Incoming:** Player 2\n\n"
        "Improved: **1** · Declined: **1** · Approximately unchanged: **1**\n\n"
        "**Takeaway:** The roster improves Rebounds but takes its biggest losses in Blocks.\n\n"
        "**Biggest gain:** Rebounds (+1.000)\n\n"
        "**Biggest loss:** Blocks (-0.500)\n\n"
        "### Category Improvements\n- Rebounds (+1.000)\n\n"
        "### Category Declines\n- Blocks (-0.500)"
    )
