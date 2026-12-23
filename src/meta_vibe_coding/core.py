"""The rules around one chat: limits, what the agent is sent, and what its reply may claim."""

import json
import logging
import re
import time
import unicodedata

from pydantic import ValidationError

from .contracts import ChatReply
from .models import IDEA_ASSESSMENTS, IDEA_QUESTIONS, ChatSession
from .settings import Limits

# What the owner can do next, by failure code. Messages say what happened.
NEXT_ACTIONS = {
    "invalid_output": "Nothing was changed. Press Retry to ask the agent again.",
    "invalid_input": "Check your entry and send it again. If that fails too, start a new idea.",
    "too_long": "Send a shorter entry. If that fails too, start a new idea.",
    "timeout": "Press Retry to ask the agent again.",
    "still_running": "Then press Retry.",
    "busy": "Wait for the running request to finish, then press Retry. This did not use an assessment.",
    "limit": "Retry cannot help. Start a new idea to continue; the last result stays on this page until then.",
    "server_limit": "Retry and a new idea cannot help. Whoever runs this app must restart it to allow more agent calls.",
    "old_page": "Then send it again.",
    "disabled": "Whoever runs this app must connect the coding agent first.",
    "unavailable": "Check the agent's installation and account, then press Retry.",
    "free_limit": "Wait, or check the agent's workspace settings, then press Retry.",
    "usage_limit": "Wait until the agent account's usage limit resets, then press Retry.",
    "agent_request": "Check the agent's model settings, then press Retry.",
}
NO_RETRY = {"limit", "server_limit", "disabled", "invalid_input", "too_long", "old_page"}
log = logging.getLogger("meta_vibe_coding")


def failure_detail(exc: BaseException) -> str:
    """Where structured data failed, for the operator's log. Never the values: they may quote the owner."""
    if isinstance(exc, ValidationError):
        # The name of an unexpected field comes from the agent, so it can hold the owner's words too.
        places = [(*e["loc"][:-1], "(unexpected field)") if e["type"] == "extra_forbidden" else e["loc"] for e in exc.errors()]
        return "; ".join(f"{'.'.join(map(str, place)) or '(root)'}: {e['msg']}" for place, e in list(zip(places, exc.errors()))[:10])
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
                "next_action": NEXT_ACTIONS.get(self.code, "Press Retry."), "retry": self.code not in NO_RETRY,
                "stopped": self.code != "still_running", "ran": self.charged()}

    def charged(self) -> bool:
        return self.invoked if self.invoked is not None else self.code not in {"busy", "disabled", "limit", "server_limit", "too_long", "invalid_input", "old_page"}


def spent(session: ChatSession, limits: Limits) -> FlowError | None:
    """Why this idea can start no further request, if it cannot."""
    if session.calls_used >= IDEA_ASSESSMENTS:
        return FlowError("limit", f"This idea has used all {IDEA_ASSESSMENTS} of its assessments. Your answers are retained.")
    if time.time() - session.started_at >= limits.session_seconds:
        return FlowError("limit", "This idea reached its time limit. Your answers are retained.")
    return None


def chat_input(session: ChatSession, provisional: bool, server_calls_left: int | None = None) -> str:
    """The agent sees the conversation and what is left of the limits, nothing else."""
    calls_left = IDEA_ASSESSMENTS - session.calls_used
    if server_calls_left is not None:
        calls_left = min(calls_left, server_calls_left)
    left_empty = still_open(session)
    return json.dumps({"conversation": [turn.model_dump(exclude_none=True) for turn in session.conversation],
        "request_provisional": provisional, "remaining_questions": IDEA_QUESTIONS - session.questions_used,
        "remaining_calls_including_this_one": calls_left,
        **({"still_open_unless_these_answers_settle_them": left_empty} if left_empty else {})}, ensure_ascii=False)


# English only, as the button sends it; the same words in another language are left to the agent.
ONLY_UNKNOWN = re.compile(r"\W*i (do not|don't) know( yet)?\W*")
# Scripts written without spaces between words, where a quote may start or end anywhere.
UNSPACED = "\u0e00-\u0eff\u1000-\u109f\u1780-\u17ff\u3040-\u30ff\u3400-\u9fff"


def _plain(text: str) -> str:
    text = unicodedata.normalize("NFC", text).replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
    return " ".join(text.casefold().split())


def only_unknown(text: str) -> bool:
    return bool(ONLY_UNKNOWN.fullmatch(_plain(text)))


def still_open(session: ChatSession) -> list[str]:
    """Decisions the owner was shown but left empty or did not know, while answering others."""
    last = max((i for i, turn in enumerate(session.conversation) if turn.role == "assistant"), default=None)
    answered = [turn for turn in session.conversation[last + 1:] if turn.asked] if last is not None else []
    if not answered:
        return []
    try:
        listed = ChatReply.model_validate_json(session.conversation[last].text).developer_view.open_questions
    except ValidationError:
        return []
    settled = {_plain(turn.asked) for turn in answered if not only_unknown(turn.text)}
    return [text for text in dict.fromkeys(listed) if _plain(text) not in settled]


def said_by_owner(quote: str, owner_messages: list[str]) -> bool:
    """True when one owner message contains these words as whole words, in this order.

    It ignores case, spacing and quotation-mark style. It cannot tell whether the words mean
    what the agent says they mean, or whether a later message replaced them.
    """
    words = _plain(quote)
    if not re.search(r"\w", words) or only_unknown(words):
        return False
    letter = rf"[^\W{UNSPACED}]"
    pattern = ((rf"(?<!{letter})" if re.match(letter, words) else "") + re.escape(words)
               + (rf"(?!{letter})" if re.search(letter + "$", words) else ""))
    return any(re.search(pattern, _plain(message)) for message in owner_messages if not only_unknown(message))


UNCONFIRMED = " (Not confirmed: the app could not find this in your own words.)"


def left_open(session: ChatSession) -> str | None:
    """The last question, when the owner has not answered it or said only that they do not know.

    Replies without a question can follow it, for example after two provisional requests. An answer to
    an open decision settles only the question it was given for.
    """
    settled = set()
    for turn in reversed(session.conversation):
        if turn.role == "owner":
            if turn.asked:
                if not only_unknown(turn.text):
                    settled.add(_plain(turn.asked))
            elif not only_unknown(turn.text):
                return None  # Whether other words answer it is for the agent to judge.
            continue
        try:
            question = ChatReply.model_validate_json(turn.text).question
        except ValidationError:  # The browser holds the session, so this text may not be a reply.
            continue
        if question:
            return None if _plain(question.text) in settled else question.text
    return None


def check_reply(reply: ChatReply, session: ChatSession, provisional: bool) -> ChatReply:
    """Keep the brief honest about what the owner said and what is still open."""
    owner_messages = [turn.text for turn in session.conversation if turn.role == "owner"]
    view = reply.developer_view.model_copy(deep=True)
    view.confirmed = [item for item in view.confirmed if said_by_owner(item.quote, owner_messages)]
    for item in reply.developer_view.confirmed:
        if item not in view.confirmed:
            view.assumptions.append(item.statement[:7900] + UNCONFIRMED)
    unanswered = [text for text in (left_open(session), reply.question and reply.question.text) if text]
    for text in unanswered:  # A reworded version cannot be recognized here.
        if _plain(text) not in {_plain(listed) for listed in view.open_questions}:
            view.open_questions.append(text)
    if view.disposition == "ready" and (unanswered or not view.confirmed):
        view.disposition = "provisional"
    # A provisional request ends clarification; its question stays as an open decision.
    return reply.model_copy(update={"developer_view": view, "question": None if provisional else reply.question})
