
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from backend.services.rag_service import (
    answer_strategy_question,
    format_retrieved_context,
    validate_citations,
)


MOCK_DOCUMENTS = [
    {
        "chunk_id": "punting.md-4",
        "source": "punting.md",
        "title": "Punt Assists (AST)",
        "content": (
            "Punting assists means deliberately deprioritizing "
            "assists to strengthen other categories."
        ),
    },
    {
        "chunk_id": "category_balance.md-4",
        "source": "category_balance.md",
        "title": "Balanced Builds Versus Punting",
        "content": (
            "A balanced roster should compete in several categories "
            "without an unavoidable weakness."
        ),
    },
]


def mock_retriever(question, top_k=3):
    return MOCK_DOCUMENTS[:top_k]


def mock_ollama_response(content):
    return SimpleNamespace(
        message=SimpleNamespace(content=content)
    )


class TestRAGService(unittest.TestCase):

    @patch("backend.services.rag_service.chat")
    def test_generates_answer_with_sources(self, mock_chat):

        mock_chat.side_effect = [
            mock_ollama_response("YES"),
            mock_ollama_response(
                "Punting assists can be effective when your roster "
                "has stronger categories to build around."
            ),
        ]

        result = answer_strategy_question(
            "When should I punt assists?",
            retriever=mock_retriever,
        )

        self.assertIn("answer", result)
        self.assertIn("sources", result)
        self.assertTrue(result["has_context"])

        self.assertEqual(len(result["sources"]), 2)
        self.assertEqual(
            result["sources"][0]["source"],
            "punting.md",
        )
        self.assertEqual(
            result["sources"][0]["chunk_id"],
            "punting.md-4",
        )

        self.assertEqual(mock_chat.call_count, 2)

    @patch("backend.services.rag_service.chat")
    def test_returns_fallback_when_no_documents(self, mock_chat):

        result = answer_strategy_question(
            "How should I build my roster?",
            retriever=lambda question, top_k=3: [],
        )

        self.assertFalse(result["has_context"])
        self.assertEqual(result["sources"], [])

        self.assertIn(
            "couldn't find enough information",
            result["answer"],
        )

        mock_chat.assert_not_called()

    def test_rejects_empty_question(self):

        with self.assertRaises(ValueError):
            answer_strategy_question(
                "   ",
                retriever=mock_retriever,
            )

    @patch("backend.services.rag_service.retrieve_strategy")
    @patch("backend.services.rag_service.chat")
    def test_uses_default_retriever(
        self,
        mock_chat,
        mock_retriever,
    ):

        mock_retriever.return_value = MOCK_DOCUMENTS

        mock_chat.side_effect = [
            mock_ollama_response("YES"),
            mock_ollama_response(
                "A balanced roster competes across multiple categories."
            ),
        ]

        result = answer_strategy_question(
            "When should I punt assists?"
        )

        mock_retriever.assert_called_once_with(
            "When should I punt assists?",
            top_k=5,
        )

        self.assertEqual(
            result["answer"],
            "A balanced roster competes across multiple categories.",
        )

    @patch("backend.services.rag_service.chat")
    def test_retrieved_context_is_sent_to_ollama(self, mock_chat):

        mock_chat.side_effect = [
            mock_ollama_response("YES"),
            mock_ollama_response(
                "Punting assists can strengthen other categories."
            ),
        ]

        answer_strategy_question(
            "When should I punt assists?",
            retriever=mock_retriever,
        )

        relevance_prompt = (
            mock_chat.call_args_list[0]
            .kwargs["messages"][0]["content"]
        )

        self.assertIn("Punting assists", relevance_prompt)
        self.assertIn("punting.md", relevance_prompt)

        answer_prompt = (
            mock_chat.call_args_list[1]
            .kwargs["messages"][1]["content"]
        )

        self.assertIn("Punting assists", answer_prompt)
        self.assertIn("Punt Assists (AST)", answer_prompt)

    @patch("backend.services.rag_service.chat")
    def test_rejects_irrelevant_context(self, mock_chat):

        mock_chat.return_value = mock_ollama_response("NO")

        result = answer_strategy_question(
            "How do I repair a refrigerator?",
            retriever=mock_retriever,
        )

        self.assertFalse(result["has_context"])
        self.assertEqual(result["sources"], [])

        self.assertIn(
            "couldn't find enough relevant information",
            result["answer"],
        )

        mock_chat.assert_called_once()

    def test_context_does_not_include_chunk_ids(self):

        context = format_retrieved_context(MOCK_DOCUMENTS)

        self.assertIn("punting.md", context)
        self.assertIn("Punt Assists (AST)", context)
        self.assertNotIn("punting.md-4", context)

    def test_citation_validation_utility(self):

        result = validate_citations(
            "Punting assists can be useful [1].",
            source_count=2,
        )

        self.assertTrue(result["valid"])
        self.assertEqual(result["citations"], [1])

    def test_citation_validation_detects_invalid_numbers(self):

        result = validate_citations(
            "This is supported by [3].",
            source_count=2,
        )

        self.assertFalse(result["valid"])
        self.assertEqual(result["invalid_citations"], [3])


if __name__ == "__main__":
    unittest.main()
