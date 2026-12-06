import pytest

from backend.services import rag_service

QUESTIONS = [
    "Why should I punt assists?",
    "What is a stars-and-scrubs draft strategy?",
    "How does shot selection affect fantasy value?",
    "Why does free throw shooting volume matter?",
    "How should I evaluate a fantasy basketball trade?",
]


@pytest.mark.usefixtures("requires_strategy_index")
def test_rag_retrieval():

    for question in QUESTIONS:

        print(f"\nQUESTION: {question}")

        results = rag_service.retrieve_strategy(question, top_k=3)

        assert len(results) > 0
        assert len(results) <= 3

        for index, chunk in enumerate(results, start=1):

            assert "chunk_id" in chunk
            assert "source" in chunk
            assert "title" in chunk
            assert "content" in chunk

            print(f"\nRESULT #{index}")
            print("Source:", chunk["source"])
            print("Title:", chunk["title"])
            print("Chunk ID:", chunk["chunk_id"])
            print("Content:", chunk["content"][:200])


if __name__ == "__main__":
    test_rag_retrieval()
