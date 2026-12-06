
import pytest

from types import SimpleNamespace
from unittest.mock import Mock

from backend.services import ollama_client, retrieval_service


@pytest.fixture
def mock_dependencies(monkeypatch, tmp_path):
    collection = Mock()
    collection.count.return_value = 5

    collection.query.return_value = {
        "ids": [[
            "draft_strategy.md-2",
            "punting.md-4",
            "punting.md-0",
            "punting.md-9",
            "category_balance.md-2",
        ]],
        "documents": [[
            "Draft according to category strengths.",
            "Punting assists increases the value of bigs.",
            "Introduction to punting.",
            "Reference material.",
            "Balance production across categories.",
        ]],
        "metadatas": [[
            {
                "source": "draft_strategy.md",
                "title": "Draft Strategy",
            },
            {
                "source": "punting.md",
                "title": "Punt Assists (AST)",
            },
            {
                "source": "punting.md",
                "title": "Introduction",
            },
            {
                "source": "punting.md",
                "title": "Sources and Scope",
            },
            {
                "source": "category_balance.md",
                "title": "Category Balance",
            },
        ]],
        "distances": [[0.1, 0.2, 0.3, 0.4, 0.5]],
    }

    collection.get.return_value = {
        "ids": ["punting.md-4"],
        "documents": [
            "Punting assists increases the value of bigs."
        ],
        "metadatas": [
            {
                "source": "punting.md",
                "title": "Punt Assists (AST)",
            }
        ],
    }

    client = Mock()
    client.get_collection.return_value = collection

    mock_client = Mock(return_value=client)

    mock_embed = Mock(
        return_value=SimpleNamespace(embeddings=[[0.1, 0.2, 0.3]])
    )

    monkeypatch.setattr(retrieval_service, "CHROMA_DIR", tmp_path)
    monkeypatch.setattr(
        retrieval_service.chromadb,
        "PersistentClient",
        mock_client,
    )

    monkeypatch.setattr(
        ollama_client.Client,
        "embed",
        mock_embed,
    )

    yield collection, mock_embed, mock_client
    retrieval_service._get_chroma_client.cache_clear()


@pytest.mark.parametrize(
    "question, expected_title",
    [
        ("Should I punt assists?", "Punt Assists (AST)"),
        ("Should I punt AST?", "Punt Assists (AST)"),
        ("Should I punt rebounds?", "Punt Rebounds (REB)"),
        ("Should I punt REB?", "Punt Rebounds (REB)"),
        ("Should I punt points?", "Punt Points (PTS)"),
        ("Should I punt steals?", "Punt Steals (STL)"),
        ("Should I punt blocks?", "Punt Blocks (BLK)"),
        ("Should I punt BLK?", "Punt Blocks (BLK)"),
        ("Should I punt turnovers?", "Punt Turnovers (TO)"),
        ("Should I punt threes?", "Punt Three-Pointers (3PM)"),
        ("Should I punt FG%?", "Punt Field Goal Percentage (FG%)"),
        ("Should I punt FT%?", "Punt Free Throw Percentage (FT%)"),
    ],
)
def test_find_matching_punt_titles(question, expected_title):
    result = retrieval_service.find_matching_punt_titles(
        question
    )

    assert result == [expected_title]


def test_multiple_punt_categories():
    result = retrieval_service.find_matching_punt_titles(
        "Should I punt assists and blocks?"
    )

    assert set(result) == {
        "Punt Assists (AST)",
        "Punt Blocks (BLK)",
    }


def test_duplicate_category_aliases():
    result = retrieval_service.find_matching_punt_titles(
        "Should I punt assists (AST)?"
    )

    assert result == ["Punt Assists (AST)"]


def test_case_insensitive_punt_matching():
    result = retrieval_service.find_matching_punt_titles(
        "SHOULD I PUNT ASSISTS?"
    )

    assert result == ["Punt Assists (AST)"]


def test_punting_keyword():
    result = retrieval_service.find_matching_punt_titles(
        "What players should I target when punting blocks?"
    )

    assert result == ["Punt Blocks (BLK)"]


def test_question_without_punt_keyword():
    result = retrieval_service.find_matching_punt_titles(
        "How can I improve my assists?"
    )

    assert result == []


def test_punt_without_specific_category():
    result = retrieval_service.find_matching_punt_titles(
        "When should I commit to a punt strategy?"
    )

    assert result == []


@pytest.mark.parametrize(
    "title, chunk_id, expected",
    [
        ("Punt Assists (AST)", "punting.md-4", True),
        ("Category Balance", "category_balance.md-2", True),
        ("Sources", "punting.md-8", False),
        ("Sources and Scope", "punting.md-9", False),
        ("Introduction", "punting.md-0", False),
        (" SOURCES ", "punting.md-8", False),
    ],
)
def test_is_answer_chunk(title, chunk_id, expected):
    chunk = {
        "title": title,
        "chunk_id": chunk_id,
    }

    assert retrieval_service.is_answer_chunk(chunk) is expected


@pytest.mark.parametrize("question", ["", "   "])
def test_retrieve_empty_question(question, mock_dependencies):
    collection, mock_embed, mock_client = mock_dependencies

    with pytest.raises(
        ValueError,
        match="Question cannot be empty",
    ):
        retrieval_service.retrieve_strategy(question)

    mock_client.assert_not_called()
    mock_embed.assert_not_called()
    collection.query.assert_not_called()


@pytest.mark.parametrize("top_k", [0, -1])
def test_invalid_top_k(top_k, mock_dependencies):
    collection, mock_embed, mock_client = mock_dependencies

    with pytest.raises(
        ValueError,
        match="top_k must be at least 1",
    ):
        retrieval_service.retrieve_strategy(
            "How should I draft?",
            top_k=top_k,
        )

    mock_client.assert_not_called()
    mock_embed.assert_not_called()
    collection.query.assert_not_called()


def test_empty_collection(mock_dependencies):
    collection, mock_embed, _ = mock_dependencies

    collection.count.return_value = 0

    result = retrieval_service.retrieve_strategy(
        "How should I draft?"
    )

    assert result == []

    mock_embed.assert_not_called()
    collection.query.assert_not_called()


def test_embedding_generation(mock_dependencies):
    _, mock_embed, _ = mock_dependencies

    question = "How should I draft?"

    retrieval_service.retrieve_strategy(question)

    mock_embed.assert_called_once_with(
        model=ollama_client.EMBEDDING_MODEL,
        input=question,
    )


def test_retrieval_reuses_client_and_resolves_current_collection(mock_dependencies):
    _, _, mock_client = mock_dependencies

    retrieval_service.retrieve_strategy("How should I draft?")
    replacement = Mock()
    replacement.count.return_value = 0
    mock_client.return_value.get_collection.return_value = replacement

    assert retrieval_service.retrieve_strategy("How should I draft?") == []
    mock_client.assert_called_once_with(path=str(retrieval_service.CHROMA_DIR))
    assert mock_client.return_value.get_collection.call_count == 2


def test_semantic_query_parameters(mock_dependencies):
    collection, _, _ = mock_dependencies

    retrieval_service.retrieve_strategy(
        "How should I draft?",
        top_k=3,
    )

    collection.query.assert_called_once_with(
        query_embeddings=[[0.1, 0.2, 0.3]],
        n_results=5,
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )


def test_candidate_count_expansion(mock_dependencies):
    collection, _, _ = mock_dependencies

    collection.count.return_value = 100

    retrieval_service.retrieve_strategy(
        "How should I draft?",
        top_k=5,
    )

    assert collection.query.call_args.kwargs["n_results"] == 25


def test_minimum_candidate_count(mock_dependencies):
    collection, _, _ = mock_dependencies

    collection.count.return_value = 100

    retrieval_service.retrieve_strategy(
        "How should I draft?",
        top_k=1,
    )

    assert collection.query.call_args.kwargs["n_results"] == 15


def test_semantic_ranking_order(mock_dependencies):
    result = retrieval_service.retrieve_strategy(
        "How should I draft?",
        top_k=3,
    )

    assert [chunk["chunk_id"] for chunk in result] == [
        "draft_strategy.md-2",
        "punting.md-4",
        "category_balance.md-2",
    ]


def test_exact_category_match_prioritized(mock_dependencies):
    collection, _, _ = mock_dependencies

    result = retrieval_service.retrieve_strategy(
        "When should I punt assists?",
        top_k=3,
    )

    assert result[0]["title"] == "Punt Assists (AST)"

    collection.get.assert_called_once_with(
        where={"title": "Punt Assists (AST)"},
        include=["documents", "metadatas"],
    )


def test_exact_match_not_in_semantic_results(mock_dependencies):
    collection, _, _ = mock_dependencies

    collection.get.return_value = {
        "ids": ["punting.md-5"],
        "documents": ["Additional punt-assists strategy."],
        "metadatas": [
            {
                "source": "punting.md",
                "title": "Punt Assists (AST)",
            }
        ],
    }

    result = retrieval_service.retrieve_strategy(
        "Should I punt assists?",
        top_k=3,
    )

    assert [chunk["chunk_id"] for chunk in result] == [
        "punting.md-4",
        "punting.md-5",
        "draft_strategy.md-2",
    ]


def test_duplicate_chunks_removed(mock_dependencies):
    result = retrieval_service.retrieve_strategy(
        "When should I punt assists?",
        top_k=5,
    )

    chunk_ids = [chunk["chunk_id"] for chunk in result]

    assert len(chunk_ids) == len(set(chunk_ids))
    assert chunk_ids.count("punting.md-4") == 1


def test_metadata_chunks_filtered(mock_dependencies):
    result = retrieval_service.retrieve_strategy(
        "How should I draft?",
        top_k=5,
    )

    chunk_ids = [chunk["chunk_id"] for chunk in result]

    assert "punting.md-0" not in chunk_ids
    assert "punting.md-9" not in chunk_ids

    assert len(result) == 3


def test_top_k_limit(mock_dependencies):
    result = retrieval_service.retrieve_strategy(
        "How should I draft?",
        top_k=2,
    )

    assert len(result) == 2


def test_no_exact_lookup_for_general_question(mock_dependencies):
    collection, _, _ = mock_dependencies

    retrieval_service.retrieve_strategy(
        "How should I draft?"
    )

    collection.get.assert_not_called()


def test_retrieved_document_structure(mock_dependencies):
    result = retrieval_service.retrieve_strategy(
        "How should I draft?"
    )

    for chunk in result:
        assert set(chunk) == {
            "chunk_id",
            "source",
            "title",
            "content",
        }

        assert isinstance(chunk["chunk_id"], str)
        assert isinstance(chunk["source"], str)
        assert isinstance(chunk["title"], str)
        assert isinstance(chunk["content"], str)


def test_retrieved_document_content(mock_dependencies):
    result = retrieval_service.retrieve_strategy(
        "How should I draft?",
        top_k=1,
    )

    assert result[0] == {
        "chunk_id": "draft_strategy.md-2",
        "source": "draft_strategy.md",
        "title": "Draft Strategy",
        "content": "Draft according to category strengths.",
    }


def test_all_candidates_filtered(mock_dependencies):
    collection, _, _ = mock_dependencies

    collection.query.return_value = {
        "ids": [["punting.md-0"]],
        "documents": [["Introduction to punting."]],
        "metadatas": [[
            {
                "source": "punting.md",
                "title": "Introduction",
            }
        ]],
        "distances": [[0.1]],
    }

    result = retrieval_service.retrieve_strategy(
        "How should I draft?"
    )

    assert result == []
