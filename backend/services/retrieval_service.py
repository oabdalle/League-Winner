import re
from functools import cache
from pathlib import Path

import chromadb

from backend.services import ollama_client

BASE_DIR = Path(__file__).resolve().parent.parent.parent
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"

COLLECTION_NAME = "fantasy_strategy"


CATEGORY_ALIASES = {
    "assists": "Punt Assists (AST)",
    "assist": "Punt Assists (AST)",
    "ast": "Punt Assists (AST)",
    "rebounds": "Punt Rebounds (REB)",
    "rebound": "Punt Rebounds (REB)",
    "reb": "Punt Rebounds (REB)",
    "points": "Punt Points (PTS)",
    "pts": "Punt Points (PTS)",
    "steals": "Punt Steals (STL)",
    "steal": "Punt Steals (STL)",
    "stl": "Punt Steals (STL)",
    "blocks": "Punt Blocks (BLK)",
    "block": "Punt Blocks (BLK)",
    "blk": "Punt Blocks (BLK)",
    "turnovers": "Punt Turnovers (TO)",
    "turnover": "Punt Turnovers (TO)",
    "three-pointers": "Punt Three-Pointers (3PM)",
    "threes": "Punt Three-Pointers (3PM)",
    "3pm": "Punt Three-Pointers (3PM)",
    "field goal percentage": "Punt Field Goal Percentage (FG%)",
    "fg%": "Punt Field Goal Percentage (FG%)",
    "free throw percentage": "Punt Free Throw Percentage (FT%)",
    "ft%": "Punt Free Throw Percentage (FT%)",
}


def find_matching_punt_titles(question: str) -> list[str]:
    """
    Identify specific punt categories mentioned in a question.
    """

    normalized = question.lower()

    if not re.search(r"\b(punt|punting|punted)\b", normalized):
        return []

    matched_titles = []

    for category, title in CATEGORY_ALIASES.items():
        if re.search(rf"(?<!\w){re.escape(category)}(?!\w)", normalized):
            if title not in matched_titles:
                matched_titles.append(title)

    return matched_titles


def is_answer_chunk(chunk: dict) -> bool:
    """
    Determine whether a chunk contains useful
    strategy content rather than document metadata.
    """

    title = chunk["title"].strip().lower()
    chunk_id = chunk["chunk_id"]

    if title in {"sources", "sources and scope"}:
        return False

    if chunk_id.endswith(".md-0"):
        return False

    return True


@cache
def _get_chroma_client(path: Path) -> chromadb.ClientAPI:
    return chromadb.PersistentClient(path=str(path))


def get_strategy_collection() -> chromadb.Collection:
    return _get_chroma_client(CHROMA_DIR).get_collection(name=COLLECTION_NAME)


def retrieve_strategy(question: str, top_k: int = 3) -> list[dict]:

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    collection = get_strategy_collection()

    collection_count = collection.count()

    if collection_count == 0:
        return []

    query_embedding = ollama_client.embed(question)

    candidate_count = min(max(top_k * 5, 15), collection_count)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=candidate_count,
        include=["documents", "metadatas", "distances"],
    )

    candidates = {}

    for index, content in enumerate(results["documents"][0]):
        chunk_id = results["ids"][0][index]
        metadata = results["metadatas"][0][index]

        candidates[chunk_id] = {
            "chunk_id": chunk_id,
            "source": metadata["source"],
            "title": metadata["title"],
            "content": content,
            "semantic_rank": index,
        }

    matched_titles = find_matching_punt_titles(question)

    for title in matched_titles:

        exact_matches = collection.get(
            where={"title": title}, include=["documents", "metadatas"]
        )

        for index, chunk_id in enumerate(exact_matches["ids"]):
            metadata = exact_matches["metadatas"][index]

            candidates[chunk_id] = {
                "chunk_id": chunk_id,
                "source": metadata["source"],
                "title": metadata["title"],
                "content": exact_matches["documents"][index],
                "semantic_rank": candidates.get(chunk_id, {}).get(
                    "semantic_rank", candidate_count
                ),
            }

    candidates = {
        chunk_id: chunk
        for chunk_id, chunk in candidates.items()
        if is_answer_chunk(chunk)
    }

    ranked_chunks = sorted(
        candidates.values(),
        key=lambda chunk: (
            0 if chunk["title"] in matched_titles else 1,
            chunk["semantic_rank"],
        ),
    )

    return [
        {
            "chunk_id": chunk["chunk_id"],
            "source": chunk["source"],
            "title": chunk["title"],
            "content": chunk["content"],
        }
        for chunk in ranked_chunks[:top_k]
    ]
