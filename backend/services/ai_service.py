from ollama import chat
from backend.services import player_service, analytics_service, roster_service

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
    limitations of the available evidence. Name this category verdict everytime

    Keep the analysis concise and evidence-based.
    """

    response = generate_response(prompt)
    return response


def analyze_roster(player_ids: list[int]) -> str:
    roster_context = roster_service.get_roster_analysis(player_ids)

    roster_stats = roster_context["roster_stats"]
    roster_scores = roster_context["roster_scores"]
    classifications = roster_context["category_classifications"]
    relative_categories = roster_context["relative_categories"]

    CATEGORY_LABELS = {
        "points": "Points",
        "rebounds": "Rebounds",
        "assists": "Assists",
        "steals": "Steals",
        "blocks": "Blocks",
        "threes_made": "Three-Pointers Made",
        "turnovers": "Turnovers",
        "fg_percentage": "Field Goal Percentage",
        "ft_percentage": "Free Throw Percentage",
    }

    formatted_relative = {
        group: [CATEGORY_LABELS.get(category, category) for category in categories]
        for group, categories in relative_categories.items()
    }

    prompt = f"""
    You are an expert fantasy basketball analyst evaluating a roster
    for a standard nine-category (9-CAT) fantasy basketball league.

    DATASET:
    - 2024-25 NBA regular season.
    - All player statistics are per-game averages.
    - The analysis is retrospective, not a future projection.
    - The reference dataset contains 569 NBA players.

    ROSTER STATISTICS (PRECALCULATED BY PYTHON):
    {roster_stats}

    CATEGORY Z-SCORES (INTERNAL ANALYSIS ONLY):
    {roster_scores}

    ABSOLUTE CATEGORY CLASSIFICATIONS:
    {classifications}

    RELATIVE ROSTER STRENGTHS AND WEAKNESSES:
    {formatted_relative}

    ANALYSIS RULES:
    - Use only the supplied statistics, scores, and classifications.
    - Never invent statistics, rankings, injuries, or projections.
    - Do not recalculate, override, or contradict Python's results.
    - Higher z-scores indicate better fantasy category performance.
    - Lower z-scores indicate worse fantasy category performance.
    - Lower turnovers are preferable.
    - FG% and FT% scores account for shooting attempt volume.

    ABSOLUTE VS RELATIVE PERFORMANCE:
    - Absolute classifications describe category performance relative
      to the reference player dataset.
    - Relative strengths are the three highest-scoring categories
      within this roster.
    - Relative weaknesses are the three lowest-scoring categories
      within this roster.
    - Relative rankings do not establish absolute category quality.
    - A category classified as average must be described as average
      in absolute terms, regardless of its relative ranking.
    - Never describe an average category as elite, dominant,
      exceptional, significantly strong, or objectively weak.
    - A relative strength may still be objectively weak.
    - A relative weakness may still be objectively strong.
    - Describe categories as "strongest relative categories" or
      "weakest relative categories" when their absolute
      classifications are average.

    FANTASY BASKETBALL CONTEXT:
    - Discuss statistical contributions to nine-category fantasy scoring.
    - Focus on roster construction and category balance.
    - Do not discuss real-world basketball tactics such as protecting
      the paint, floor spacing, or limiting opponents' scoring.
    - Do not suggest players improve their basketball skills.
    - Recommendations must focus on fantasy roster construction,
      acquisitions, trades, or category balance.
    - Do not claim the roster will win or lose specific categories
      without opponent data.
    - Do not treat low turnovers alone as evidence of strong
      overall fantasy value.
    - Do not make claims about individual players unless their
      supporting statistics are explicitly provided.
    - Prioritize improving the roster's relatively weakest categories.
    - Recommend maintaining existing relative strengths rather than
    suggesting they require additional improvement.
    - Never describe average-classified categories as struggling,
    poor, or significantly weak solely because they rank in
    the roster's bottom three.
    - Always analyze the roster collectively, not individual players.
    - Never attribute a roster-level strength or weakness to a
    specific or hypothetical player.
    - Describe absolute category classifications exactly as provided
    by Python. Never introduce classifications that are absent.
    - Do not infer future upside, ceilings, or projections from
    retrospective per-game statistics.

    OUTPUT RULES:
    - Never display raw z-scores or numerical category scores.
    - Translate analytical results into clear fantasy basketball language.
    - Identify exactly three relative strengths and three
      relative weaknesses by category name.
    - Respect the supplied absolute classifications.
    - Never exaggerate average categories as significant strengths
      or significant weaknesses.
    - Do not create numbered lists or additional subsections.
    - Do not repeat category lists in separate sections.
    - Use exactly the four headings specified below.
    - Keep each section to approximately two or three sentences.
    - Avoid repetitive explanations and unnecessary qualifications.
    - Do not include an introduction or conclusion outside
      the four required sections.
    - Never mention the term "z-score" or describe the
    underlying mathematical calculations in the response.

    FORMATTING RULES:
    - Use Markdown formatting.
    - Each section heading must begin with "### ".
    - Put a blank line after each heading.
    - Do not place section headings and descriptions on the same line.

    RESPONSE FORMAT:

    Roster Overview:
    Summarize the roster's overall nine-category composition.
    Explain whether the absolute category classifications indicate
    a balanced or uneven roster.

    Category Strengths:
    Identify the three highest-ranked relative categories.
    Explain their significance in nine-category fantasy basketball.
    Clearly distinguish relative strengths from absolute strengths.
    Do not exaggerate their performance.

    Category Weaknesses:
    Identify the three lowest-ranked relative categories.
    Explain their significance in nine-category fantasy basketball.
    Clearly distinguish relative weaknesses from absolute weaknesses.
    Do not exaggerate their performance.

    Fantasy Basketball Verdict:
    Provide an overall assessment of the roster's category balance.
    Suggest which categories could benefit from improvements through
    roster construction, trades, or player acquisitions.
    Do not introduce unsupported predictions.

    Keep the entire response concise, accurate, and evidence-based.
    """

    response = generate_response(prompt)
    return response
