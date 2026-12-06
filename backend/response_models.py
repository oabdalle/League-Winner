from typing import Literal

from pydantic import BaseModel


class HomeResponse(BaseModel):
    message: str
    status: str


class ChatResponse(BaseModel):
    response: str | None


class PlayerCategoryRanks(BaseModel):
    points: int
    rebounds: int
    assists: int
    steals: int
    blocks: int
    threes_made: int
    fg_pct: int
    ft_pct: int
    turnovers: int


class PlayerRanksResponse(BaseModel):
    player_id: int
    category_ranks: PlayerCategoryRanks


class PlayerAnalysisResponse(PlayerRanksResponse):
    compared_with: int | None
    analysis: str | None


RosterCategory = Literal[
    "points",
    "rebounds",
    "assists",
    "steals",
    "blocks",
    "threes_made",
    "turnovers",
    "fg_percentage",
    "ft_percentage",
]
RosterCategoryScores = dict[RosterCategory, float]
RosterClassification = Literal["elite", "strong", "average", "weak", "very weak"]


class RosterStats(BaseModel):
    points: float
    rebounds: float
    assists: float
    steals: float
    blocks: float
    threes_made: float
    turnovers: float
    fg_percentage: float | None
    ft_percentage: float | None


class RankedRosterCategory(BaseModel):
    rank: int
    score: float


class RelativeRosterCategories(BaseModel):
    ranked_categories: dict[RosterCategory, RankedRosterCategory]
    strongest: RosterCategoryScores
    weakest: RosterCategoryScores


class CategoryContributor(BaseModel):
    player_id: int
    player_name: str
    category_score: float


class RosterCategoryDiagnostic(RankedRosterCategory):
    top_contributors: list[CategoryContributor]
    bottom_contributors: list[CategoryContributor]


class RosterPlayerProfile(BaseModel):
    player_id: int
    player_name: str
    games_played: int
    minutes: float
    concerns: list[Literal["limited_availability", "limited_playing_time"]]
    flagged: bool


class RosterProfile(BaseModel):
    roster_size: int
    flagged_count: int
    low_games_count: int
    low_minutes_count: int
    flagged_percentage: float
    high_risk: bool
    flagged_players: list[RosterPlayerProfile]


class RosterStrategyOption(BaseModel):
    id: str
    title: str
    action: str


class RosterStrategyPlan(BaseModel):
    primary_weakness: str
    severity: RosterClassification
    protect: list[str]
    options: list[RosterStrategyOption]


class RosterAnalysisResponse(BaseModel):
    analysis: str
    roster_stats: RosterStats
    roster_scores: RosterCategoryScores
    category_classifications: dict[RosterCategory, RosterClassification]
    relative_categories: RelativeRosterCategories
    roster_diagnostics: dict[RosterCategory, RosterCategoryDiagnostic]
    roster_profile: RosterProfile
    strategy_plan: RosterStrategyPlan


class TradeAnalysis(BaseModel):
    before: RosterCategoryScores
    after: RosterCategoryScores
    changes: RosterCategoryScores
    roster_player_ids: list[int]
    updated_roster_player_ids: list[int]
    outgoing_player_ids: list[int]
    incoming_player_ids: list[int]


class TradeAnalysisResponse(BaseModel):
    analysis: TradeAnalysis
    ai_analysis: str


class StrategySource(BaseModel):
    chunk_id: str
    source: str
    title: str
    content: str


class StrategyAnswerResponse(BaseModel):
    answer: str
    sources: list[StrategySource]
    has_context: bool
