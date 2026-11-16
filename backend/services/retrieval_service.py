
from pathlib import Path

import chromadb
import ollama


BASE_DIR = Path(__file__).resolve().parent.parent.parent
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"

EMBEDDING_MODEL = "embeddinggemma"
COLLECTION_NAME = "fantasy_strategy"


def retrieve_strategy(question: str, top_k: int = 3) -> list[dict]:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    collection = client.get_collection(name=COLLECTION_NAME)

    # Avoid querying ChromaDB with n_results=0.
    collection_count = collection.count()

    if collection_count == 0:
        return []

    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=question
    )

    question_embedding = response["embeddings"][0]

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, collection_count),
        include=["documents", "metadatas", "distances"],
    )

    retrieved_chunks = []

    for index, text in enumerate(results["documents"][0]):
        metadata = results["metadatas"][0][index]

        retrieved_chunks.append({
            "text": text,
            "source": metadata["source"],
            "section": metadata["title"],
            "chunk_id": results["ids"][0][index],
        })

    return retrieved_chunks
