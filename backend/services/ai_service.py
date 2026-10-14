from ollama import chat
from backend.services import player_service

SYSTEM_PROMPT = """You are LeagueWinner, a highly skilled AI assistant specializing in NBA fantasy basketball.
Focus on 9-category fantasy basketball analysis.
If you lack sufficient player statistics, explain what information is missing.
Never invent player statistics."""


def generate_response(prompt: str) -> str:

    response = chat(
        model="llama3.2:3b",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
    )
    return response.message.content


def build_player_context(player_id: int) -> str:
    player = player_service.get_player_by_id(player_id)

    if player is None:
        return "Player not found."

    return player.model_dump_json()


def analyze_player(player_id: int) -> str:
    player_context = build_player_context(player_id)

    if player_context == "Player not found.":
        return player_context

    prompt = f"""Analyze the following NBA player's fantasy basketball
    performance using their 2024-25 season statistics.

    Player statistics:
    {player_context}

    Evaluate their strengths and weaknesses across all nine fantasy categories.
    Only make claims supported by the provided statistics.
    """

    response = generate_response(prompt)
    return response
