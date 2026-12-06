"""Shared Ollama transport and defaults for the backend AI workflows."""

import os
from collections.abc import Mapping, Sequence
from functools import cache
from math import isfinite
from typing import Any

from ollama import Client

DEFAULT_CHAT_MODEL = "llama3.2:3b"
EMBEDDING_MODEL = "embeddinggemma"


@cache
def get_client() -> Client:
    configured_timeout = os.getenv("OLLAMA_TIMEOUT_SECONDS")
    if not configured_timeout:
        return Client()

    try:
        timeout = float(configured_timeout)
    except ValueError as error:
        raise RuntimeError(
            "OLLAMA_TIMEOUT_SECONDS must be a positive number."
        ) from error
    if not isfinite(timeout) or timeout <= 0:
        raise RuntimeError("OLLAMA_TIMEOUT_SECONDS must be a positive number.")

    return Client(timeout=timeout)


def chat(
    *,
    messages: Sequence[Mapping[str, str | None]],
    seed: int | None = None,
    response_schema: dict[str, Any] | None = None,
) -> str | None:
    options = {"temperature": 0}
    if seed is not None:
        options["seed"] = seed

    response = get_client().chat(
        model=os.getenv("OLLAMA_CHAT_MODEL", DEFAULT_CHAT_MODEL),
        messages=messages,
        format=response_schema,
        options=options,
    )
    return response.message.content


def embed(text: str) -> list[float]:
    response = get_client().embed(model=EMBEDDING_MODEL, input=text)
    return response.embeddings[0]
