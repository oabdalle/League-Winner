
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from backend.services.rag_service import answer_strategy_question


MOCK_DOCUMENTS = [
    {
        "text": "Punting assists means deliberately deprioritizing assists "
                "to strengthen other categories.",
        "source": "punting.md",
        "section": "Punt Assists",
        "chunk_id": "punting-assists-001",
    },
    {
        "text": "A balanced roster should compete in several categories "
                "without an unavoidable weakness.",
        "source": "category_balance.md",
        "section": "Balanced Builds Versus Punting",
        "chunk_id": "category-balance-004",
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
        mock_chat.return_value = mock_ollama_response(
            "Punting assists can be effective when your roster "
            "has stronger categories to build around. [1]"
        )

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

        mock_chat.assert_called_once()

    @patch("backend.services.rag_service.chat")
    def test_returns_fallback_when_no_documents(self, mock_chat):
        result = answer_strategy_question(
            "How should I build my roster?",
            retriever=lambda question, top_k=3: [],
        )

        self.assertFalse(result["has_context"])
        self.assertEqual(result["sources"], [])
        self.assertIn("couldn't find enough information", result["answer"])

        # Ollama should not be called when no documents are retrieved.
        mock_chat.assert_not_called()

    def test_rejects_empty_question(self):
        with self.assertRaises(ValueError):
            answer_strategy_question(
                "   ",
                retriever=mock_retriever,
            )

@patch("backend.services.rag_service.retrieve_strategy")
def test_uses_default_retriever(self, mock_retriever):
    mock_retriever.return_value = self.mock_documents

    with patch("backend.services.rag_service.chat") as mock_chat:
        mock_chat.return_value.message.content = "Test answer"

        result = answer_strategy_question(
            "When should I punt assists?"
        )

    mock_retriever.assert_called_once_with(
        "When should I punt assists?",
        top_k=3
    )

    self.assertEqual(result["answer"], "Test answer")

    @patch("backend.services.rag_service.chat")
    def test_retrieved_context_is_sent_to_ollama(self, mock_chat):
        mock_chat.return_value = mock_ollama_response(
            "Punting assists can be a viable strategy. [1]"
        )

        answer_strategy_question(
            "When should I punt assists?",
            retriever=mock_retriever,
        )

        call_args = mock_chat.call_args
        messages = call_args.kwargs["messages"]

        user_message = messages[1]["content"]

        self.assertIn("punting.md", user_message)
        self.assertIn("Punt Assists", user_message)
        self.assertIn("When should I punt assists?", user_message)


if __name__ == "__main__":
    unittest.main()
