from pydantic import BaseModel, Field


class Player(BaseModel):
    id: int
    name: str
    team: str

    games_played: int = Field(ge=0)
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
