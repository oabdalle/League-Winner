
from backend.services.rag_service import answer_strategy_question
from backend.services.retrieval_service import retrieve_strategy


if __name__ == "__main__":
    question = "When should I consider punting assists in a 9-cat league?"

    documents = retrieve_strategy(question, top_k=10)

    print("\nQUESTION:")
    print(question)

    print("\nRETRIEVED DOCUMENTS:")

for index, document in enumerate(documents, start=1):
    print(f"\n[{index}] {document['source']} | {document['section']}")
    print(f"Chunk ID: {document['chunk_id']}")
    print(document["text"])

    result = answer_strategy_question(question)

    print("\nGENERATED ANSWER:")
    print(result["answer"])

    print("\nSOURCES:")
    for source in result["sources"]:
        print(f"- {source['source']} | {source['title']}")

    print("\nHAS CONTEXT:")
    print(result["has_context"])
