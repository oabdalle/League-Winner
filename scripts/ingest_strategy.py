import chromadb
import ollama
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STRATEGY_DIR = BASE_DIR / "data" / "strategy"
CHROMA_DIR = BASE_DIR / "data" / "chroma_db"
COLLECTION_NAME = "fantasy_strategy"
EMBEDDING_MODEL = "embeddinggemma"


def load_strategy_documents() -> list[dict]:
    documents = []

    for file_path in sorted(STRATEGY_DIR.glob("*.md")):

        content = file_path.read_text(encoding="utf-8")

        documents.append({"source": file_path.name, "content": content})

    return documents


def chunk_document(document: dict) -> list[dict]:
    chunks = []

    source = document["source"]
    content = document["content"]

    sections = content.split("\n## ")

    for index, section in enumerate(sections):

        section = section.strip()

        if not section:
            continue

        lines = section.split("\n", 1)

        heading = lines[0].lstrip("# ").strip()

        text = lines[1].strip() if len(lines) > 1 else ""

        if not text:
            continue

        chunks.append(
            {
                "chunk_id": f"{source}-{index}",
                "source": source,
                "title": heading,
                "content": text,
            }
        )

    return chunks


def prepare_strategy_chunks() -> list[dict]:

    documents = load_strategy_documents()

    all_chunks = []

    for document in documents:

        chunks = chunk_document(document)

        all_chunks.extend(chunks)

    return all_chunks


def ingest_strategy_chunks():

    chunks = prepare_strategy_chunks()

    if not chunks:
        raise ValueError("No strategy chunks found.")

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))

    collection = client.get_or_create_collection(name=COLLECTION_NAME)

    texts = [f"{chunk['title']}\n{chunk['content']}" for chunk in chunks]

    response = ollama.embed(model=EMBEDDING_MODEL, input=texts)

    embeddings = response["embeddings"]

    collection.upsert(
        ids=[chunk["chunk_id"] for chunk in chunks],
        embeddings=embeddings,
        documents=texts,
        metadatas=[
            {"source": chunk["source"], "title": chunk["title"]} for chunk in chunks
        ],
    )

    print(f"Stored {len(chunks)} chunks in ChromaDB.")
    print(f"Collection contains {collection.count()} records.")


if __name__ == "__main__":
    ingest_strategy_chunks()
