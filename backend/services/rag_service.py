
from backend.services.retrieval_service import retrieve_strategy
from ollama import chat


MODEL_NAME = "llama3.2:3b"
TOP_K = 3


SYSTEM_PROMPT = """
You are LeagueWinner, a fantasy basketball strategy assistant.

Your job is to answer questions about 9-category head-to-head fantasy
basketball strategy.

Use the retrieved strategy documents as your primary source of information.

Rules:
- Every strategic recommendation must be supported by the retrieved context.
- Do not introduce additional strategic rules or assumptions.
- Do not invent statistics, player information, projections, or sources.
- You may draw reasonable conclusions from the documents, but distinguish
  conclusions from explicitly stated guidance.
- If the context does not support a specific recommendation, acknowledge
  that limitation instead of filling the gap with general fantasy advice.
- Combine information from multiple passages when it helps answer the question.
- Keep answers concise and directly address the question.
- Avoid repeating the same recommendation in multiple paragraphs.
- Keep answers between 75 and 125 words.
- Avoid repeating conclusions or limitations.
- Start with a direct answer whenever possible.
- If the context is insufficient, briefly explain what is missing.
"""


def answer_strategy_question(
    question: str,
    retriever=None
) -> dict:
    """
    Generate a fantasy basketball strategy answer using retrieved documents.

    The retriever must return documents containing:
    text, source, section, and chunk_id.
    """

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    # Use the real retrieval function unless a mock is provided.
    if retriever is None:
        retriever = retrieve_strategy

    documents = retriever(question, top_k=TOP_K)

    if not documents:
        return {
            "answer": (
                "I couldn't find enough information in the strategy "
                "documents to answer that question."
            ),
            "sources": [],
            "has_context": False
        }

    context_parts = []
    sources = []

    # Build the context and source references.
    for index, document in enumerate(documents, start=1):
        text = document["text"]
        source = document["source"]
        section = document["section"]
        chunk_id = document["chunk_id"]

        context_parts.append(
            f"[{index}]\n"
            f"Source: {source}\n"
            f"Section: {section}\n"
            f"Content: {text}"
        )

        sources.append({
            "title": section,
            "source": source,
            "chunk_id": chunk_id,
            "content": text
        })

    # Combine all retrieved documents into one context.
    context = "\n\n".join(context_parts)

    user_prompt = f"""
Use the following retrieved strategy documents to answer the question.

RETRIEVED CONTEXT:
{context}

QUESTION:
{question}

When referencing information from the documents, include the matching
reference number, such as [1] or [2].

If the documents do not adequately answer the question, explain what
information is missing rather than guessing.
"""

    # Generate one answer using the complete retrieved context.
    response = chat(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ],
        options={
            "temperature": 0
        }
    )

    answer = response.message.content.strip()

    return {
        "answer": answer,
        "sources": sources,
        "has_context": True
    }
