import requests

API_URL = "http://127.0.0.1:8000"


def ask_strategy(question: str) -> dict:

    response = requests.post(
        f"{API_URL}/strategy/ask", json={"question": question}, timeout=120
    )

    response.raise_for_status()

    return response.json()
