import ollama


def test_strategy_embedding(requires_ollama):
    response = ollama.embed(
        model="embeddinggemma",
        input="Punting assists means deprioritizing assists in fantasy basketball.",
    )

    assert len(response["embeddings"]) == 1
    assert response["embeddings"][0]
