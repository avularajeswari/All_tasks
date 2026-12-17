
from pydantic import BaseModel, Field


class EmailDraft(BaseModel):
    subject: str = Field(min_length=1)
    body: str = Field(min_length=1)
    personalisation_points: list[str] = Field(default_factory=list)
