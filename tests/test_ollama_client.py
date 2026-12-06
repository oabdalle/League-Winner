from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from backend.services import ollama_client


@pytest.fixture
def sdk_client(monkeypatch):
    client_factory = Mock()
    ollama_client.get_client.cache_clear()
    monkeypatch.setattr(ollama_client, "Client", client_factory)
    yield client_factory
    ollama_client.get_client.cache_clear()


def test_chat_and_embeddings_share_configured_client(monkeypatch, sdk_client):
    monkeypatch.setenv("OLLAMA_TIMEOUT_SECONDS", "90.5")
    monkeypatch.setenv("OLLAMA_CHAT_MODEL", "configured-model")
    client = sdk_client.return_value
    client.chat.return_value = SimpleNamespace(message=SimpleNamespace(content="reply"))
    client.embed.return_value = SimpleNamespace(embeddings=[[0.1, 0.2]])
    messages = [{"role": "user", "content": "question"}]
    schema = {"type": "object"}

    assert ollama_client.chat(messages=messages, seed=42, response_schema=schema) == "reply"
    assert ollama_client.embed("question") == [0.1, 0.2]

    sdk_client.assert_called_once_with(timeout=90.5)
    client.chat.assert_called_once_with(
        model="configured-model",
        messages=messages,
        format=schema,
        options={"temperature": 0, "seed": 42},
    )
    client.embed.assert_called_once_with(model="embeddinggemma", input="question")


def test_chat_defaults_preserve_unseeded_generation(monkeypatch, sdk_client):
    monkeypatch.delenv("OLLAMA_TIMEOUT_SECONDS", raising=False)
    monkeypatch.delenv("OLLAMA_CHAT_MODEL", raising=False)
    sdk_client.return_value.chat.return_value = SimpleNamespace(
        message=SimpleNamespace(content=None)
    )
    messages = [{"role": "user", "content": "question"}]

    assert ollama_client.chat(messages=messages) is None

    sdk_client.assert_called_once_with()
    sdk_client.return_value.chat.assert_called_once_with(
        model="llama3.2:3b", messages=messages, format=None, options={"temperature": 0}
    )
