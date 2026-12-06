from backend.services import ollama_client


def test_strategy_embedding(requires_ollama):
    embedding = ollama_client.embed(
        "Punting assists means deprioritizing assists in fantasy basketball."
    )

    assert embedding
