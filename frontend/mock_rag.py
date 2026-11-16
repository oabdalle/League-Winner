def get_mock_rag_response(question: str) -> dict:

    return {
        "answer": (
            "Punting assists involves deliberately deprioritizing "
            "assists to strengthen production in other categories. "
            "This can increase the value of players who contribute "
            "rebounds, blocks, and efficient field goal shooting."
        ),
        "sources": [
            {
                "chunk_id": "punting.md-4",
                "source": "punting.md",
                "title": "Punt Assists (AST)",
            }
        ],
        "has_context": True,
    }
