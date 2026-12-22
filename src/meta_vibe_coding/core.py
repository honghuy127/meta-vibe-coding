"""The rules around one chat: limits, what the agent is sent, and what its reply may claim."""

import json
import logging
import re
import time

from pydantic import ValidationError

from .contracts import ChatReply
from .models import IDEA_ASSESSMENTS, IDEA_QUESTIONS, ChatSession
from .settings import Limits

# What the owner can do next, by failure code. Messages say what happened.
NEXT_ACTIONS = {
    "invalid_output": "Nothing was changed. Press Retry to ask the agent again.",
    "invalid_input": "Check your entry and send it again. If that fails too, start a new idea.",
    "timeout": "Press Retry to ask the agent again.",
    "busy": "Wait for the running request to finish, then press Retry. This did not use an assessment.",
    "limit": "Retry cannot help. Start a new idea to continue; the last result stays on this page until then.",
    "server_limit": "Retry and a new idea cannot help. Whoever runs this app must restart it to allow more agent calls.",
    "disabled": "Whoever runs this app must connect the coding agent first.",
    "unavailable": "Check the agent's installation and account, then press Retry.",
    "free_limit": "Wait, or check the agent's workspace settings, then press Retry.",
    "usage_limit": "Wait until the agent account's usage limit resets, then press Retry.",
    "agent_request": "Check the agent's model settings, then press Retry.",
}
NO_RETRY = {"limit", "server_limit", "disabled", "invalid_input"}
log = logging.getLogger("meta_vibe_coding")


def failure_detail(exc: BaseException) -> str:
    """Where structured data failed, for the operator's log. Never the values: they may quote the owner."""
    if isinstance(exc, ValidationError):
        return "; ".join(f"{'.'.join(map(str, e['loc'])) or '(root)'}: {e['msg']}" for e in exc.errors()[:10])
    return f"{type(exc).__name__}: {exc}"[:300]


class FlowError(Exception):
    # False when no agent process was started, so the idea is not charged an assessment.
    # None leaves the decision to the failure code.
    invoked: bool | None = None

    def __init__(self, code: str, message: str):
        self.code, self.message = code, message
        super().__init__(message)

    def payload(self) -> dict:
        return {"code": self.code, "message": self.message,
                "next_action": NEXT_ACTIONS.get(self.code, "Press Retry."), "retry": self.code not in NO_RETRY}

    def charged(self) -> bool:
        return self.invoked if self.invoked is not None else self.code not in {"busy", "disabled", "limit", "server_limit"}


def spent(session: ChatSession, limits: Limits) -> FlowError | None:
    """Why this idea can start no further request, if it cannot."""
    if session.calls_used >= IDEA_ASSESSMENTS:
        return FlowError("limit", f"This idea has used all {IDEA_ASSESSMENTS} of its assessments. Your answers are retained.")
    if time.time() - session.started_at >= limits.session_seconds:
        return FlowError("limit", "This idea reached its time limit. Your answers are retained.")
    return None


def chat_input(session: ChatSession, provisional: bool) -> str:
    """The agent sees the conversation and what is left of the limits, nothing else."""
    return json.dumps({"conversation": [turn.model_dump() for turn in session.conversation],
        "request_provisional": provisional, "remaining_questions": IDEA_QUESTIONS - session.questions_used,
        "remaining_calls_including_this_one": IDEA_ASSESSMENTS - session.calls_used}, ensure_ascii=False)


UNKNOWN_REPLIES = {"i do not know", "i don't know"}


def _plain(text: str) -> str:
    return " ".join(text.replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"').casefold().split())


def said_by_owner(quote: str, owner_messages: list[str]) -> bool:
    """True when one owner message contains these words as whole words, in this order.

    It ignores case, spacing and quotation-mark style. It cannot tell whether the words mean
    what the agent says they mean, or whether a later message replaced them.
    """
    words = _plain(quote)
    if not re.search(r"\w", words) or words.strip(" .!") in UNKNOWN_REPLIES:
        return False
    pattern = (r"(?<!\w)" if re.match(r"\w", words) else "") + re.escape(words) + (r"(?!\w)" if re.search(r"\w$", words) else "")
    return any(re.search(pattern, _plain(message)) for message in owner_messages)


def check_reply(reply: ChatReply, owner_messages: list[str], provisional: bool) -> ChatReply:
    """Keep the brief honest about what the owner said and what is still open."""
    view = reply.developer_view.model_copy(deep=True)
    view.confirmed = [item for item in view.confirmed if said_by_owner(item.quote, owner_messages)]
    for item in reply.developer_view.confirmed:
        if item not in view.confirmed:
            view.assumptions.append(f"{item.statement} (Not confirmed: the agent did not quote your words for this.)")
    if reply.question is not None and reply.question.text not in view.open_questions:
        view.open_questions.append(reply.question.text)  # The brief carries no separate question.
    if view.disposition == "ready" and (reply.question is not None or not view.confirmed):
        view.disposition = "provisional"
    # A provisional request ends clarification; its question stays as an open decision.
    return reply.model_copy(update={"developer_view": view, "question": None if provisional else reply.question})
