import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import app
from backend.services import rag_service

client = TestClient(app)


MOCK_DOCUMENTS = [
    {
        {
            "content": "Punting assists means deliberately deprioritizing assists...",
            "source": "punting.md",
            "title": "Punt Assists",
            "chunk_id": "punting-assists-001",
        }
    },
    {
        {
            "content": "Punting assists means you should focus on bigs...",
            "source": "punting.md",
            "title": "Punt Assists",
            "chunk_id": "punting-assists-002",
        }
    },
]


def mock_retriever(question, top_k=3):
    return MOCK_DOCUMENTS[:top_k]


class TestRAGAPI(unittest.TestCase):

    def test_strategy_endpoint_returns_answer_and_sources(self):

        mock_ollama_response = SimpleNamespace(
            message=SimpleNamespace(
                content=(
                    "Punting assists can be effective when your roster "
                    "has stronger categories to build around. [1]"
                )
            )
        )

        with patch(
            "backend.services.rag_service.chat",
            return_value=mock_ollama_response,
        ):

            with patch(
                "backend.main.answer_strategy_question",
                side_effect=lambda question: (
                    rag_service.answer_strategy_question(
                        question,
                        retriever=mock_retriever,
                    )
                ),
            ):

                response = client.post(
                    "/strategy/ask",
                    json={"question": "When should I punt assists?"},
                )

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertIn("answer", data)
        self.assertIn("sources", data)
        self.assertTrue(data["has_context"])

        self.assertEqual(len(data["sources"]), 2)
        self.assertEqual(
            data["sources"][0]["source"],
            "punting.md",
        )

    def test_strategy_endpoint_rejects_empty_question(self):

        response = client.post(
            "/strategy/ask",
            json={"question": "   "},
        )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
