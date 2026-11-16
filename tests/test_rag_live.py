
from backend.services.rag_service import answer_strategy_question


MOCK_DOCUMENTS = [
    {
        "text": (
            "Punting assists means deliberately deprioritizing "
            "assists to strengthen other categories. Managers "
            "should target players who contribute strongly in "
            "categories such as rebounds, blocks, and field goal percentage."
        ),
        "source": "punting.md",
        "section": "Punt Assists",
        "chunk_id": "punting-assists-001",
    },
    {
        "text": (
            "A balanced roster should compete in several categories "
            "without an obvious, unavoidable weakness. Complementary "
            "players can help cover one another's gaps."
        ),
        "source": "category_balance.md",
        "section": "Balanced Builds Versus Punting",
        "chunk_id": "category-balance-004",
    },
]


def mock_retriever(question, top_k=3):
    return MOCK_DOCUMENTS[:top_k]


if __name__ == "__main__":
    question = "When should I consider punting assists in a 9-cat league?"

    result = answer_strategy_question(
        question,
        retriever=mock_retriever,
    )

    print("\nQUESTION:")
    print(question)

    print("\nGENERATED ANSWER:")
    print(result["answer"])

    print("\nSOURCES:")
    for source in result["sources"]:
        print(f"- {source['source']} | {source['title']}")

    print("\nHAS CONTEXT:")
    print(result["has_context"])
