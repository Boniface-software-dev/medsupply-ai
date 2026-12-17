from pydantic import BaseModel, Field


class AIAskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)


class AIAskResponse(BaseModel):
    answer: str

