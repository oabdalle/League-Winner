"""Deterministic strategy options for a calculated roster."""


def build_strategy_plan(roster_context: dict, labels: dict) -> dict:
    diagnostics = roster_context["roster_diagnostics"]
    classifications = roster_context["category_classifications"]
    profile = roster_context["roster_profile"]

    ranked = sorted(diagnostics, key=lambda cat: diagnostics[cat]["rank"])

    severity = {"very weak": 2, "weak": 1}

    weak_categories = [cat for cat in ranked if classifications[cat] in severity]

    weak_categories.sort(
        key=lambda cat: (-severity[classifications[cat]], diagnostics[cat]["score"])
    )

    primary = weak_categories[0] if weak_categories else ranked[-1]
    primary_label = labels[primary]
    primary_classification = classifications[primary]

    protect = [cat for cat in ranked if classifications[cat] in {"strong", "elite"}]

    improvement_methods = {
        "ft_percentage": "Replace negative FT-impact players with efficient, high-volume free-throw shooters, accounting for shooting attempts.",
        "fg_percentage": "Replace negative FG-impact players with efficient, high-volume field-goal shooters, accounting for shooting attempts.",
        "turnovers": "Replace high-turnover players with lower-turnover alternatives while considering lost production in other categories.",
        "threes_made": "Target high-volume three-point shooters without unnecessarily sacrificing existing strengths.",
        "points": "Target higher-scoring players while considering their impact on percentages and turnovers.",
        "rebounds": "Target stronger rebounders without unnecessarily sacrificing other category production.",
        "assists": "Target playmakers who improve assists while accounting for their turnover production.",
        "steals": "Target players with strong steal production without unnecessarily sacrificing offense.",
        "blocks": "Target shot-blockers who improve defensive production without unnecessarily sacrificing other categories.",
    }

    improvement = improvement_methods[primary]

    consider_punt = primary_classification == "very weak" or (
        primary_classification == "weak"
        and len(weak_categories) == 1
        and len(protect) >= 4
        and not profile["high_risk"]
    )

    if consider_punt:
        options = [
            {
                "id": "punt",
                "title": f"Consider punting {primary_label}",
                "action": (
                    f"Accept the weakness in {primary_label} "
                    "and focus resources on other winnable categories."
                ),
            },
            {
                "id": "repair",
                "title": f"Attempt to repair {primary_label}",
                "action": improvement,
            },
        ]

    else:
        options = [
            {
                "id": "improve",
                "title": f"Improve {primary_label}",
                "action": improvement,
            },
            {
                "id": "preserve",
                "title": "Preserve the current build",
                "action": (
                    f"Accept the relative weakness in {primary_label} "
                    "if improving it would significantly damage "
                    "stronger categories."
                ),
            },
        ]

    low_minute_players = [
        p for p in profile["flagged_players"] if "limited_playing_time" in p["concerns"]
    ]

    if low_minute_players:
        low_minute_players.sort(key=lambda p: p["minutes"])

        candidates = ", ".join(p["player_name"] for p in low_minute_players[:3])

        depth_option = {
            "id": "upgrade_depth",
            "title": "Upgrade Low-Production Roster Spots",
            "action": (
                f"Review the playing time and fantasy value of "
                f"{candidates}. Consider replacing low-minute "
                f"players with more productive options who improve "
                f"{primary_label} while preserving established "
                "strengths. Verify current roles and availability "
                "before dropping anyone."
            ),
        }

        if len(low_minute_players) >= 3:
            options.insert(0, depth_option)
        else:
            options.append(depth_option)

    if profile["high_risk"]:
        options = [
            option
            for option in options
            if option["title"] != "Preserve the current build"
        ]

    return {
        "primary_weakness": primary_label,
        "severity": primary_classification,
        "protect": [labels[cat] for cat in protect],
        "options": options,
    }


def get_roster_priorities(roster_context: dict) -> dict:
    diagnostics = roster_context["roster_diagnostics"]
    classifications = roster_context["category_classifications"]

    severity = {
        "very weak": 2,
        "weak": 1,
    }
    priority_categories = [
        category
        for category, classification in classifications.items()
        if classification.lower() in severity
    ]

    priority_categories.sort(
        key=lambda category: (
            -severity[classifications[category].lower()],
            diagnostics[category]["score"],
        )
    )

    protect_categories = [
        category
        for category, classification in classifications.items()
        if classification.lower() in {"strong", "elite"}
    ]

    protect_categories.sort(
        key=lambda category: diagnostics[category]["score"],
        reverse=True,
    )

    return {
        "prioritize": priority_categories,
        "protect": protect_categories,
    }
