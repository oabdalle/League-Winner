import ollama
import pytest
from chromadb.errors import NotFoundError

from backend.services import retrieval_service

collect_ignore = ["scripts/test_roster.py"]


@pytest.fixture(scope="session")
def requires_ollama():
    try:
        ollama.list()
    except ConnectionError as error:
        pytest.skip(f"Ollama is unavailable: {error}")


@pytest.fixture(scope="session")
def requires_strategy_index(requires_ollama):
    if not retrieval_service.CHROMA_DIR.is_dir():
        pytest.skip("The local fantasy strategy index has not been built.")

    client = retrieval_service.chromadb.PersistentClient(
        path=str(retrieval_service.CHROMA_DIR)
    )
    try:
        client.get_collection(name=retrieval_service.COLLECTION_NAME)
    except NotFoundError:
        pytest.skip("The local fantasy strategy collection has not been built.")
