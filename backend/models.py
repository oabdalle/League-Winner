from pydantic import BaseModel, Field


class Player(BaseModel):
    id: int
    name: str
    team: str
    points: float = Field(ge=0)
    rebounds: float = Field(ge=0)
    assists: float = Field(ge=0)