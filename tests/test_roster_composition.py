from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from backend.models import Player
from backend.services import ai_service, player_service, roster_service

LABELS = {
    "points": "Points",
    "rebounds": "Rebounds",
    "assists": "Assists",
    "steals": "Steals",
    "blocks": "Blocks",
    "threes_made": "Three-Pointers",
    "turnovers": "Turnovers",
    "fg_percentage": "FG%",
    "ft_percentage": "FT%",
}


def make_player(
    player_id: int,
    name: str,
    *,
    games_played: int = 70,
    minutes: float = 28.0,
) -> Player:
    """Construct a valid Player; only GP/MPG vary in participation tests."""
    return Player(
        id=player_id,
        name=name,
        team="TEST",
        games_played=games_played,
        minutes=minutes,
        points=10.0,
        rebounds=3.0,
        assists=2.0,
        steals=1.0,
        blocks=0.2,
        turnovers=1.0,
        threes_made=1.0,
        threes_attempted=3.0,
        fg_attempted=8.0,
        fg_made=4.0,
        fg_pct=50.0,
        ft_attempted=2.0,
        ft_made=1.0,
        ft_pct=50.0,
    )


def make_context(
    rows: list[tuple[str, float, str]],
    players: list[Player],
) -> dict:
    """Build a deterministic nine-category API-like context without Ollama."""
    assert len(rows) == 9
    assert set(category for category, _, _ in rows) == set(LABELS)

    diagnostics = {
        category: {
            "rank": index,
            "score": score,
            "top_contributors": [],
            "bottom_contributors": [],
        }
        for index, (category, score, _) in enumerate(rows, start=1)
    }
    classifications = {category: classification for category, _, classification in rows}

    return {
        "roster_stats": {},
        "roster_scores": {},
        "category_classifications": classifications,
        "relative_categories": {},
        "roster_diagnostics": diagnostics,
        "roster_profile": roster_service.get_roster_profile(players),
    }


@pytest.fixture
def big_man_context() -> dict:
    """Specialized, healthy roster: protect interior strengths, address FT%."""
    rows = [
        ("fg_percentage", 2.750, "elite"),
        ("rebounds", 2.690, "elite"),
        ("blocks", 1.980, "elite"),
        ("points", 0.900, "strong"),
        ("assists", 0.300, "average"),
        ("steals", 0.100, "average"),
        ("turnovers", -0.710, "average"),
        ("threes_made", -0.980, "weak"),
        ("ft_percentage", -1.670, "very weak"),
    ]
    return make_context(
        rows,
        [make_player(i, f"Big {i}") for i in range(1, 16)],
    )


@pytest.fixture
def low_minute_context() -> dict:
    """Four of 15 low-minute players => high risk; Points is weak."""
    rows = [
        ("turnovers", 0.599, "average"),
        ("fg_percentage", 0.191, "average"),
        ("blocks", -0.172, "average"),
        ("rebounds", -0.250, "average"),
        ("ft_percentage", -0.320, "average"),
        ("steals", -0.400, "average"),
        ("threes_made", -0.550, "average"),
        ("assists", -0.650, "average"),
        ("points", -0.761, "weak"),
    ]
    players = [make_player(i, f"Regular {i}") for i in range(1, 12)]
    players += [
        make_player(12, "Adam Flagler", minutes=5.5),
        make_player(13, "Alex Ducas", minutes=6.0),
        make_player(14, "Adama Sanogo", minutes=5.4),
        make_player(15, "Aaron Holiday", minutes=12.8),
    ]
    return make_context(rows, players)


class TestRosterComposition:
    @pytest.mark.parametrize(
        "gp,mpg,expected_concerns",
        [
            (70, 30.0, []),
            (20, 30.0, ["limited_availability"]),
            (70, 9.0, ["limited_playing_time"]),
            (20, 9.0, ["limited_availability", "limited_playing_time"]),
        ],
    )
    def test_player_playtime_flags(
        self, gp: int, mpg: float, expected_concerns: list[str]
    ) -> None:
        player = make_player(1, "Example", games_played=gp, minutes=mpg)
        actual = roster_service.analyze_player_playtime(player)
        assert set(actual["concerns"]) == set(expected_concerns)
        assert actual["flagged"] is bool(expected_concerns)
        assert actual["games_played"] == gp
        assert actual["minutes"] == mpg

    def test_participation_cutoffs_are_exclusive(self) -> None:
        """45 GP / 18 MPG should not be flagged; below either is flagged."""
        at_cutoff = make_player(1, "Cutoff", games_played=45, minutes=18.0)
        just_below = make_player(2, "Below", games_played=44, minutes=17.9)
        assert roster_service.analyze_player_playtime(at_cutoff)["flagged"] is False
        assert set(roster_service.analyze_player_playtime(just_below)["concerns"]) == {
            "limited_availability",
            "limited_playing_time",
        }

    def test_profile_does_not_double_count_player_with_both_flags(self) -> None:
        players = [
            make_player(1, "Healthy"),
            make_player(2, "Low GP", games_played=20),
            make_player(3, "Low MPG", minutes=8.0),
            make_player(4, "Both", games_played=20, minutes=8.0),
        ]
        profile = roster_service.get_roster_profile(players)
        assert profile["roster_size"] == 4
        assert profile["flagged_count"] == 3  # Not 4 despite overlapping flags
        assert profile["low_games_count"] == 2
        assert profile["low_minutes_count"] == 2
        assert profile["flagged_percentage"] == 75.0
        assert profile["high_risk"] is True
        assert len(profile["flagged_players"]) == 3

    def test_roster_below_risk_threshold(self) -> None:
        players = [make_player(i, f"Player {i}") for i in range(1, 16)]
        for player in players[:3]:
            player.minutes = 12.0
        profile = roster_service.get_roster_profile(players)
        assert profile["flagged_count"] == 3
        assert profile["flagged_percentage"] == 20.0
        assert profile["high_risk"] is False

    def test_strategy_prioritizes_very_weak_and_protects_strengths(
        self, big_man_context: dict
    ) -> None:
        plan = ai_service.build_strategy_plan(big_man_context, LABELS)
        assert plan["primary_weakness"] == "FT%"
        assert plan["severity"] == "very weak"
        assert {"FG%", "Rebounds", "Blocks"}.issubset(set(plan["protect"]))
        assert [option["title"] for option in plan["options"]] == [
            "Consider punting FT%",
            "Attempt to repair FT%",
        ]
        assert [option["id"] for option in plan["options"]] == ["punt", "repair"]

    def test_high_risk_roster_prioritizes_depth_and_removes_preserve(
        self, low_minute_context: dict
    ) -> None:
        profile = low_minute_context["roster_profile"]
        assert profile["flagged_count"] == 4
        assert profile["high_risk"] is True

        plan = ai_service.build_strategy_plan(low_minute_context, LABELS)
        titles = [option["title"] for option in plan["options"]]
        assert plan["primary_weakness"] == "Points"
        assert titles == [
            "Upgrade Low-Production Roster Spots",
            "Improve Points",
        ]
        assert "Preserve the current build" not in titles
        assert [option["id"] for option in plan["options"]] == [
            "upgrade_depth",
            "improve",
        ]
        assert "Adama Sanogo" in plan["options"][0]["action"]

    def test_no_objectively_weak_categories_falls_back_to_lowest_ranked(
        self, low_minute_context: dict
    ) -> None:
        context = dict(low_minute_context)
        context["category_classifications"] = {
            category: "average" for category in LABELS
        }
        context["roster_profile"] = roster_service.get_roster_profile(
            [make_player(i, f"Healthy {i}") for i in range(1, 16)]
        )
        plan = ai_service.build_strategy_plan(context, LABELS)
        assert plan["primary_weakness"] == "Points"
        assert plan["severity"] == "average"
        assert [option["title"] for option in plan["options"]] == [
            "Improve Points",
            "Preserve the current build",
        ]
        assert [option["id"] for option in plan["options"]] == ["improve", "preserve"]

    def test_prompt_contains_exact_strategy_options_and_participation(
        self, low_minute_context: dict
    ) -> None:
        context = dict(low_minute_context)
        context["strategy_plan"] = ai_service.build_strategy_plan(context, LABELS)
        prompt = ai_service.build_roster_prompt(context)
        assert (
            "OPTION 1\nID: upgrade_depth\nTitle: Upgrade Low-Production Roster Spots"
            in prompt
        )
        assert "OPTION 2\nID: improve\nTitle: Improve Points" in prompt
        assert "recommended_option_id" in prompt
        assert "Flagged players: 4" in prompt
        assert "Limited playing time: 4" in prompt
        assert "High participation risk: True" in prompt
        assert "Adama Sanogo" in prompt
        assert "Points" in prompt

    def test_analyze_roster_returns_complete_result_without_calling_ollama(
        self, monkeypatch: pytest.MonkeyPatch, low_minute_context: dict
    ) -> None:
        # Exercise real strategy/prompt logic, but do not contact Ollama.
        monkeypatch.setattr(
            ai_service.roster_service,
            "get_roster_analysis",
            lambda _player_ids: dict(low_minute_context),
        )
        prompts = []

        def fake_generate_roster_ai(
            prompt: str, roster_context: dict
        ) -> ai_service.RosterAIResponse:
            prompts.append(prompt)
            return ai_service.RosterAIResponse(
                roster_identity="This roster needs more productive minutes.",
                strategic_tradeoffs="Upgrading depth could improve scoring.",
                recommended_option_id=roster_context["strategy_plan"]["options"][0][
                    "id"
                ],
                recommendation_reason="Prioritize low-production roster spots.",
                strategy_risks="New players might affect other categories.",
            )

        monkeypatch.setattr(ai_service, "generate_roster_ai", fake_generate_roster_ai)
        result = ai_service.analyze_roster(list(range(1, 16)))
        assert result["analysis"].startswith("### Roster Identity")
        assert "### Strategic Trade-offs" in result["analysis"]
        assert "### Recommendation" in result["analysis"]
        assert "**Upgrade Low-Production Roster Spots**" in result["analysis"]
        assert "**Strategy Risks:**" in result["analysis"]
        assert result["strategy_plan"]["options"][0]["id"] == "upgrade_depth"
        for key in (
            "roster_stats",
            "roster_scores",
            "category_classifications",
            "relative_categories",
            "roster_diagnostics",
            "roster_profile",
            "strategy_plan",
            "analysis",
        ):
            assert key in result
        assert len(prompts) == 1

    def test_analyze_roster_shows_fallback_when_ai_fails(
        self, monkeypatch: pytest.MonkeyPatch, low_minute_context: dict
    ) -> None:
        monkeypatch.setattr(
            ai_service.roster_service,
            "get_roster_analysis",
            lambda _player_ids: dict(low_minute_context),
        )
        monkeypatch.setattr(
            ai_service, "generate_roster_ai", lambda _prompt, _ctx: None
        )
        result = ai_service.analyze_roster(list(range(1, 16)))
        assert "AI Analysis Unavailable" in result["analysis"]
        assert result["strategy_plan"]["options"][0]["id"] == "upgrade_depth"

    def test_api_returns_full_result(
        self, monkeypatch: pytest.MonkeyPatch, low_minute_context: dict
    ) -> None:
        # Patch the endpoint dependency so HTTP test never contacts Ollama.
        import backend.main as main

        result = {
            "analysis": "### Roster Identity\nMock AI analysis.",
            **low_minute_context,
            "strategy_plan": ai_service.build_strategy_plan(low_minute_context, LABELS),
        }
        monkeypatch.setattr(main, "analyze_roster", lambda _player_ids: result)

        with TestClient(main.app) as client:
            response = client.post(
                "/roster/analyze", json={"player_ids": list(range(1, 16))}
            )

        assert response.status_code == 200, response.text
        body = response.json()
        assert "strategy_plan" in body
        assert "roster_profile" in body
        assert "roster_diagnostics" in body
        assert "analysis" in body
        assert len(body["strategy_plan"]["options"]) == 2

    def test_api_rejects_roster_with_fewer_than_twelve_players(self) -> None:
        import backend.main as main

        with TestClient(main.app) as client:
            response = client.post(
                "/roster/analyze", json={"player_ids": list(range(1, 12))}
            )
        assert response.status_code == 422

    def test_api_rejects_unknown_roster_player(self, monkeypatch) -> None:
        from backend.main import app

        players = [make_player(i, f"Player {i}") for i in range(1, 12)]
        dataset = player_service.PlayerDataset(players)
        monkeypatch.setattr(player_service, "get_player_dataset", lambda: dataset)

        with TestClient(app) as client:
            response = client.post(
                "/roster/analyze", json={"player_ids": list(range(1, 13))}
            )

        assert response.status_code == 400
        assert response.json()["detail"] == "Player not found: 12"

    def test_api_reports_unavailable_shooting_percentage(self, monkeypatch) -> None:
        from backend.main import app

        players = [
            make_player(i, f"Player {i}").model_copy(
                update={"ft_attempted": 0.0, "ft_made": 0.0, "ft_pct": 0.0}
            )
            for i in range(1, 13)
        ]
        dataset = player_service.PlayerDataset(players)
        monkeypatch.setattr(player_service, "get_player_dataset", lambda: dataset)
        monkeypatch.setattr(
            ai_service, "generate_roster_ai", lambda _prompt, _ctx: None
        )

        with TestClient(app) as client:
            response = client.post(
                "/roster/analyze", json={"player_ids": list(range(1, 13))}
            )

        assert response.status_code == 200, response.text
        result = response.json()
        assert result["roster_stats"]["ft_percentage"] is None
        assert result["roster_stats"]["fg_percentage"] == 50.0
        assert set(result["roster_scores"]) == set(LABELS)

    def test_strategy_ids_are_unique_within_each_plan(
        self, big_man_context: dict, low_minute_context: dict
    ) -> None:
        for context in (big_man_context, low_minute_context):
            plan = ai_service.build_strategy_plan(context, LABELS)
            ids = [option["id"] for option in plan["options"]]
            assert all(isinstance(option_id, str) and option_id for option_id in ids)
            assert len(ids) == len(set(ids))

    def test_roster_ai_validator_detects_incorrect_classification(self) -> None:
        context = {
            "category_classifications": {
                "ft_percentage": "strong",
                "turnovers": "weak",
            },
            "strategy_plan": {
                "options": [
                    {"id": "punt", "title": "Consider punting Turnovers"},
                    {"id": "repair", "title": "Attempt to repair Turnovers"},
                ]
            },
        }
        analysis = ai_service.RosterAIResponse(
            roster_identity="This roster has offensive strengths. FT% is Average.",
            strategic_tradeoffs="Reducing turnovers may cost assists.",
            recommended_option_id="punt",
            recommendation_reason="Preserve established production.",
            strategy_risks="The roster remains weak in Turnovers.",
        )
        errors = ai_service.validate_roster_ai_response(analysis, context)
        assert len(errors) == 1
        assert "ft_percentage" in errors[0]
        assert "average" in errors[0]
        assert "strong" in errors[0]

    def test_roster_ai_validator_rejects_unoffered_strategy_id(self) -> None:
        context = {
            "category_classifications": {"ft_percentage": "strong"},
            "strategy_plan": {
                "options": [{"id": "repair", "title": "Attempt to repair FT%"}]
            },
        }
        analysis = ai_service.RosterAIResponse(
            roster_identity="FT% is Strong.",
            strategic_tradeoffs="Trading may affect other categories.",
            recommended_option_id="punt",  # Valid ID elsewhere, not offered here.
            recommendation_reason="Maintain the current core.",
            strategy_risks="Other categories may suffer.",
        )
        errors = ai_service.validate_roster_ai_response(analysis, context)
        assert len(errors) == 1
        assert "punt" in errors[0]
        assert "repair" in errors[0]

    def test_generate_roster_ai_retries_after_factual_error(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        context = {
            "category_classifications": {
                "ft_percentage": "strong",
                "turnovers": "weak",
            },
            "strategy_plan": {
                "options": [
                    {"id": "punt", "title": "Consider punting Turnovers"},
                    {"id": "repair", "title": "Attempt to repair Turnovers"},
                ]
            },
        }
        bad = ai_service.RosterAIResponse(
            roster_identity="FT% is Average.",
            strategic_tradeoffs="Turnovers are Weak.",
            recommended_option_id="punt",
            recommendation_reason="Preserve strengths.",
            strategy_risks="Turnovers remain a weakness.",
        )
        good = ai_service.RosterAIResponse(
            roster_identity="FT% is Strong.",
            strategic_tradeoffs="Turnovers are Weak.",
            recommended_option_id="punt",
            recommendation_reason="Preserve strengths.",
            strategy_risks="Turnovers remain a weakness.",
        )
        responses = iter([bad.model_dump_json(), good.model_dump_json()])
        calls = []

        def fake_chat(**kwargs):
            # Copy the messages: the retry function mutates its messages list.
            calls.append(
                {
                    **kwargs,
                    "messages": [message.copy() for message in kwargs["messages"]],
                }
            )
            return SimpleNamespace(message=SimpleNamespace(content=next(responses)))

        monkeypatch.setattr(ai_service, "chat", fake_chat)

        reviewer = Mock(return_value=ai_service.RosterAIReview(issues=[]))
        monkeypatch.setattr(ai_service, "review_roster_ai_response", reviewer)
        result = ai_service.generate_roster_ai("Analyze this roster.", context)
        assert result is not None
        assert result.roster_identity == "FT% is Strong."
        assert result.recommended_option_id == "punt"
        assert len(calls) == 2
        reviewer.assert_called_once_with("Analyze this roster.", result)
        retry_messages = calls[1]["messages"]
        assert len(retry_messages) == 3
        assert [message["role"] for message in retry_messages] == [
            "user",
            "assistant",
            "user",
        ]
        assert "FT% is Average." in retry_messages[1]["content"]
        feedback = retry_messages[2]["content"]
        assert "ft_percentage" in feedback
        assert "average" in feedback
        assert "strong" in feedback
        assert "punt" in feedback

    def test_generate_roster_ai_retries_after_invalid_strategy_id(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        context = {
            "category_classifications": {"ft_percentage": "strong"},
            "strategy_plan": {
                "options": [
                    {"id": "punt", "title": "Consider punting FT%"},
                    {"id": "repair", "title": "Attempt to repair FT%"},
                ]
            },
        }
        invalid = ai_service.RosterAIResponse(
            roster_identity="FT% is Strong.",
            strategic_tradeoffs="Changing the team may harm other categories.",
            recommended_option_id="punt_ft",  # Not an allowed ID.
            recommendation_reason="Keep strengths intact.",
            strategy_risks="FT% remains vulnerable.",
        )
        corrected = invalid.model_copy(update={"recommended_option_id": "punt"})
        responses = iter([invalid.model_dump_json(), corrected.model_dump_json()])
        calls = []

        def fake_chat(**kwargs):
            calls.append(
                {
                    **kwargs,
                    "messages": [message.copy() for message in kwargs["messages"]],
                }
            )
            return SimpleNamespace(message=SimpleNamespace(content=next(responses)))

        monkeypatch.setattr(ai_service, "chat", fake_chat)

        reviewer = Mock(return_value=ai_service.RosterAIReview(issues=[]))
        monkeypatch.setattr(ai_service, "review_roster_ai_response", reviewer)
        result = ai_service.generate_roster_ai("Analyze this roster.", context)
        assert result is not None
        assert result.recommended_option_id == "punt"
        assert len(calls) == 2
        reviewer.assert_called_once_with("Analyze this roster.", result)
        assert "punt_ft" in calls[1]["messages"][2]["content"]
        assert "punt" in calls[1]["messages"][2]["content"]

    def test_generate_roster_ai_returns_none_after_two_failures(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        context = {
            "category_classifications": {"ft_percentage": "strong"},
            "strategy_plan": {
                "options": [{"id": "punt", "title": "Consider punting FT%"}]
            },
        }
        invalid = ai_service.RosterAIResponse(
            roster_identity="FT% is Average.",
            strategic_tradeoffs="Repairing a weakness may be costly.",
            recommended_option_id="punt",
            recommendation_reason="Preserve offensive production.",
            strategy_risks="Other categories could decline.",
        )
        calls = []

        def fake_chat(**kwargs):
            calls.append(kwargs)
            return SimpleNamespace(
                message=SimpleNamespace(content=invalid.model_dump_json())
            )

        monkeypatch.setattr(ai_service, "chat", fake_chat)

        reviewer = Mock(return_value=ai_service.RosterAIReview(issues=[]))
        monkeypatch.setattr(ai_service, "review_roster_ai_response", reviewer)
        result = ai_service.generate_roster_ai("Analyze this roster.", context)
        assert result is None
        assert len(calls) == 2
        reviewer.assert_not_called()
