from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STRATEGY_DIR = BASE_DIR / "data" / "strategy"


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
