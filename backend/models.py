from pydantic import BaseModel, Field, field_validator


class Player(BaseModel):
    id: int
    name: str
    team: str

    games_played: int = Field(ge=0)
    minutes: float = Field(ge=0)
    points: float = Field(ge=0)
    rebounds: float = Field(ge=0)
    assists: float = Field(ge=0)
    steals: float = Field(ge=0)
    blocks: float = Field(ge=0)
    turnovers: float = Field(ge=0)
    threes_made: float = Field(ge=0)
    threes_attempted: float = Field(ge=0)
    fg_attempted: float = Field(ge=0)
    fg_made: float = Field(ge=0)
    fg_pct: float = Field(ge=0, le=100)
    ft_attempted: float = Field(ge=0)
    ft_made: float = Field(ge=0)
    ft_pct: float = Field(ge=0, le=100)


class ChatRequest(BaseModel):
    prompt: str


class StrategyQuestion(BaseModel):
    question: str = Field(min_length=1)

    @field_validator("question")
    @classmethod
    def validate_question(cls, question: str):
        if not question.strip():
            raise ValueError("Question cannot be empty")

        return question.strip()


class RosterRequest(BaseModel):
    player_ids: list[int] = Field(min_length=12, max_length=15)

    @field_validator("player_ids")
    @classmethod
    def validate_unique_players(cls, player_ids: list[int]):
        if len(player_ids) != len(set(player_ids)):
            raise ValueError("Duplicate players can not be drafted")

        return player_ids


class TradeRequest(BaseModel):
    roster_player_ids: list[int] = Field(min_length=12, max_length=15)
    outgoing_player_ids: list[int] = Field(min_length=1)
    incoming_player_ids: list[int] = Field(min_length=1)

    @field_validator("roster_player_ids")
    @classmethod
    def validate_unique_roster_players(cls, player_ids: list[int]):
        if len(player_ids) != len(set(player_ids)):
            raise ValueError("Duplicate players cannot be drafted")

        return player_ids

    @field_validator("outgoing_player_ids", "incoming_player_ids")
    @classmethod
    def validate_unique_trade_players(cls, player_ids: list[int]):
        if len(player_ids) != len(set(player_ids)):
            raise ValueError("Duplicate players cannot be included in a trade")

        return player_ids
