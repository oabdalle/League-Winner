from backend.services.rag_service import answer_strategy_question, validate_citations
from backend.services.retrieval_service import retrieve_strategy

QUESTIONS = [
    "When should I consider punting assists in a 9-cat league?",
    "What are the advantages of a balanced 9-cat roster?",
    "What are the benefits and risks of stars-and-scrubs drafting?",
    "How should I evaluate a fantasy basketball trade?",
    "Why does free throw attempt volume matter?",
]


def test_rag_question(question: str):
    """
    Test retrieval and answer generation for a strategy question.
    """

    print("\n" + "=" * 80)
    print(f"QUESTION: {question}")
    print("=" * 80)

    documents = retrieve_strategy(question, top_k=10)

    print("\nRETRIEVED DOCUMENTS:")

    for index, document in enumerate(documents, start=1):
        print(f"\n[{index}] " f"{document['source']} | {document['title']}")
        print(f"Chunk ID: {document['chunk_id']}")
        print(document["content"][:250])

    result = answer_strategy_question(question)

    citation_check = validate_citations(result["answer"], len(result["sources"]))

    print("\nCITATION VALIDATION:")
    print("Valid:", citation_check["valid"])
    print("Citations:", citation_check["citations"])
    print("Invalid:", citation_check["invalid_citations"])

    print("\nGENERATED ANSWER:")
    print(result["answer"])

    print("\nSOURCES:")

    for source in result["sources"]:
        print(f"- {source['source']} | {source['title']}")

    print("\nHAS CONTEXT:")
    print(result["has_context"])


if __name__ == "__main__":

    for question in QUESTIONS:
        test_rag_question(question)

    print("\n" + "=" * 80)
    print("ALL FIVE RAG QUESTIONS COMPLETED")
    print("=" * 80)
