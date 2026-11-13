from ollama import chat
from backend.services import player_service, analytics_service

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
        options={"temperature": 0, "seed": 42},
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

    category_ranks = analytics_service.get_player_category_ranks(player_id)

    category_classifications = analytics_service.classify_player_categories(player_id)

    formatted_ranks = "\n".join(
        f"{category}: rank {rank} out of 569 players"
        for category, rank in category_ranks.items()
    )

    prompt = f"""
    You are analyzing an NBA player for a 9-category fantasy basketball league.

    PLAYER STATISTICS (2024-25 NBA regular season):
    {player_context}

    CATEGORY RANKINGS (EXACT VALUES — DO NOT RECALCULATE):
    {formatted_ranks}

    CATEGORY CLASSIFICATIONS (PRECALCULATED BY PYTHON):
    {category_classifications}

    CLASSIFICATION RULES:
    - These classifications are calculated by the analytics engine.
    - Do not recalculate, override, or contradict them.
    - Only describe a category as elite or strong if Python classifies it that way.
    - An above-average category is not automatically a standout strength.
    - Average and below-average categories must never be described as strengths.
    - Low turnovers alone do not establish strong fantasy value.
    - These classifications describe category rankings, not overall fantasy player value.

    RANKING METHODOLOGY:
    - Rankings include all 569 players in the dataset, including players
    who may not be relevant to standard fantasy basketball rosters.
    - These rankings are not equivalent to overall fantasy player rankings.   
    - Rankings cover only the nine standard fantasy categories.
    - Games played is contextual information, not a ranked fantasy category.
    - A lower numerical rank indicates a better position within that category.
    - Rank 1 represents the highest statistical value for points, rebounds,
    assists, steals, blocks, threes made, FG%, and FT%.
    - For turnovers, rank 1 represents the lowest turnovers per game.    
    - Players with identical statistical values share the same rank.
    - Rankings do not apply a minimum-games threshold, do not treat low sample size as definitive proof
    - Shooting percentages are ranked without adjusting for attempt volume.

    ANALYSIS INSTRUCTIONS:
    - Evaluate strengths and weaknesses across the nine fantasy categories.
    - Use the supplied rankings to contextualize statistical production.
    - Use games played only to describe how many games the player appeared in.
    - Do not infer minutes played, starting status, injuries, or team role.
    - Interpret FG% and FT% alongside their respective attempt volumes.
    - Do not treat low turnovers alone as evidence of strong fantasy value.
    - Do not invent statistics or make unsupported future projections.
    - Clearly identify this as a retrospective 2024-25 analysis.
    - Do not describe a player as a starter, bench player, reserve,
    or rotation player unless that information is explicitly provided.
    - Low turnovers must not be presented as a category strength
    without considering the player's offensive production.

    RESPONSE FORMAT:
    Player Overview:
    A summary of the player's statistical performance.

    Category Strengths:
    Identify only categories where the player ranks meaningfully well.
    If the player has no clear statistical strengths, explicitly state that
    no standout category strengths are evident.
    Do not present average or below-average production as a strength.
    If there are no strengths to be listed, cut out this section entirely rather then leaving a blank section
    
    Category Weaknesses:
    Identify categories where the player performs poorly relative to the dataset.
    If there are no strengths to be listed, cut out this section entirely rather then leaving a blank section


    Fantasy Basketball Verdict:
    Explain the player's overall 9-category fantasy usefulness and the
    limitations of the available evidence. 
    Dictate their stats and explain how they might fit into a fantasy basketball roster based on the supplied data.
    Name this category "verdict" everytime.

    Keep the analysis limited to a paragraph and ensure it is evidence-based.
    """

    response = generate_response(prompt)
    return response
