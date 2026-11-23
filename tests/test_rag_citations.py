from backend.services.rag_service import validate_citations


def test_valid_citations():
    answer = "This strategy improves roster fit [1] and [2]."

    result = validate_citations(answer, source_count=3)

    assert result["valid"] is True
    assert result["invalid_citations"] == []


def test_invalid_citations():
    answer = "This strategy improves roster fit [1] and [4]."

    result = validate_citations(answer, source_count=3)

    assert result["valid"] is False
    assert result["invalid_citations"] == [4]


def test_missing_citations():
    answer = "This strategy improves roster fit."

    result = validate_citations(answer, source_count=3)

    assert result["valid"] is False
    assert result["citations"] == []
