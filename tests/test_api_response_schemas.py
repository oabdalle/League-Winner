from backend.main import app


def test_openapi_documents_nested_response_models():
    spec = app.openapi()
    responses = {
        ("/", "get"): "HomeResponse",
        ("/ai/chat", "post"): "ChatResponse",
        ("/player/{player_id}/ranks", "get"): "PlayerRanksResponse",
        ("/player/{player_id}/analysis", "get"): "PlayerAnalysisResponse",
        ("/roster/analyze", "post"): "RosterAnalysisResponse",
        ("/trade/analyze", "post"): "TradeAnalysisResponse",
        ("/strategy/ask", "post"): "StrategyAnswerResponse",
    }

    for (path, method), model in responses.items():
        response = spec["paths"][path][method]["responses"]["200"]
        schema = response["content"]["application/json"]["schema"]
        assert schema["$ref"] == f"#/components/schemas/{model}"

    schemas = spec["components"]["schemas"]
    assert "fg_pct" in schemas["PlayerCategoryRanks"]["required"]
    assert schemas["RosterStats"]["properties"]["fg_percentage"]["anyOf"] == [
        {"type": "number"},
        {"type": "null"},
    ]
    assert schemas["TradeAnalysis"]["properties"]["changes"]["additionalProperties"] == {
        "type": "number"
    }
    assert schemas["StrategyAnswerResponse"]["properties"]["sources"]["items"] == {
        "$ref": "#/components/schemas/StrategySource"
    }
