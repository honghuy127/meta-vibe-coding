"""The chat session shared by the page and the server, and what a request reports."""

import time
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Text = Annotated[str, Field(min_length=1, max_length=8000)]
# Agent requests, questions and messages one idea may use. The server keeps its own call allowance.
IDEA_ASSESSMENTS = 7
IDEA_QUESTIONS = 5
OPEN_ANSWERS = 20
CHAT_TURNS = 160


class Model(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)


class ChatTurn(Model):
    role: Literal["owner", "assistant"]
    text: Annotated[str, Field(min_length=1, max_length=30_000)]
    # The open decision this owner message answers, kept apart because these are not the owner's words.
    asked: Text | None = None


class ChatSession(Model):
    """Everything about one idea. The browser holds it; the server keeps nothing."""
    conversation: list[ChatTurn] = Field(min_length=1, max_length=CHAT_TURNS)
    questions_used: int = Field(default=0, ge=0, le=IDEA_QUESTIONS)
    calls_used: int = Field(default=0, ge=0, le=IDEA_ASSESSMENTS)
    started_at: float = Field(default_factory=time.time, gt=0)
    # The latest structured reply; None while a newer owner message is unanswered.
    result: dict | None = None

    @model_validator(mode="after")
    def check_turns(self) -> Self:
        if self.conversation[0].role != "owner":
            raise ValueError("A chat starts with the owner's idea")
        if self.result is not None and self.conversation[-1].role != "assistant":
            raise ValueError("A current result must answer the latest owner message")
        return self


class OpenAnswer(Model):
    question: Text
    text: Text


class ChatRequest(Model):
    session: ChatSession
    request_id: Text
    answer: Text | None = None
    answers: list[OpenAnswer] = Field(default=[], max_length=OPEN_ANSWERS)  # To open decisions of the result.
    provisional: bool = False


class Usage(Model):
    agent: str
    agent_version: str | None = None
    model: str | None = None
    elapsed_seconds: float = Field(ge=0)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    cost: float | None = Field(default=None, ge=0)
