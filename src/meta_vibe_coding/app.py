"""Local HTTP interface; reasoning is delegated to one coding agent."""

import hashlib
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .agents import AGENTS, Agent, CodingAgent
from .core import NEXT_ACTIONS, FlowError, chat_input, check_reply, failure_detail, log, spent
from .models import (CHAT_TURNS, IDEA_ASSESSMENTS, IDEA_QUESTIONS, ChatRequest, ChatSession, ChatTurn,
                     Model, Text)
from .settings import load_limits


class StartRequest(Model):
    idea: Text


STATIC = Path(__file__).parent / "static"


def page_script() -> tuple[str, str]:
    """The page's code with a name for this version of the app, so that a page opened before an update can be told apart."""
    script = (STATIC / "app.js").read_text()
    code = "".join([script, *(path.read_text() for path in sorted(STATIC.parent.glob("*.py")))])
    build = hashlib.sha256(code.encode()).hexdigest()[:16]
    return build, script.replace("__BUILD__", build)


def create_app(agent: Agent | None = None) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]", "testserver"])
    limits = load_limits()
    adapter = agent if agent is not None else CodingAgent(limits=limits)
    build, script = page_script()

    def reported(error: FlowError) -> dict:
        failure = error.payload()
        return {**failure, "stopped": failure["stopped"] and not getattr(adapter, "still_running", False)}

    def refused(status: int, code: str, message: str, **more) -> JSONResponse:
        """A request that was not accepted. It never echoes the input."""
        return JSONResponse({"code": code, "error": message, "failure": {**reported(FlowError(code, message)), **more}}, status_code=status)

    @app.middleware("http")
    async def local_boundary(request: Request, call_next):
        if request.method == "POST":
            origin = request.headers.get("origin")
            expected = f"{request.url.scheme}://{request.headers.get('host', '')}"
            if origin and origin != expected:
                return refused(403, "invalid_input", "Cross-origin requests are not allowed.")
            page = request.headers.get("x-app-build")
            if origin and page != build:  # Only browsers send an origin.
                # Pages without a build forget refused input at the next entry, so they must hold on to this one.
                return refused(409, "old_page", "The app was updated after this page was opened, so nothing was sent. "
                               "Copy what you still need from this page, then reload it.", **({} if page else {"retry": True}))
            if request.headers.get("content-type", "").split(";")[0] != "application/json":
                return refused(415, "invalid_input", "Use application/json.")
            if len(await request.body()) > 128_000:
                return refused(413, "too_long", "This is too long to send.")
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_request, _exc):
        return refused(422, "invalid_input", "The app could not accept this request.")

    @app.get("/app.js")
    async def page_code():
        return Response(script, media_type="text/javascript")

    @app.get("/api/config")
    async def config():
        return {"agent": getattr(adapter, "agent", "test-double"),
                "requested_model": getattr(adapter, "model", None),
                "enabled": getattr(adapter, "enabled", True), "implemented_agents": list(AGENTS),
                "limits": {"request_seconds": limits.request_seconds, "session_seconds": limits.session_seconds,
                           "idea_assessments": IDEA_ASSESSMENTS, "server_calls": getattr(adapter, "max_calls", None)},
                "server_calls_left": getattr(adapter, "calls_left", None),
                "data_notice": "Your idea and replies go through this coding agent to its configured model. That may be local or remote. The agent and provider may retain transcripts; use fictional inputs during prototype review.",
                "allowance_notice": f"Each idea can be assessed up to {IDEA_ASSESSMENTS} times, within {limits.session_seconds / 60:.0f} minutes of starting it. Separately, this server allows at most {getattr(adapter, 'max_calls', IDEA_ASSESSMENTS)} agent calls in total until it is restarted; a new idea does not reset that. Model usage and billing belong to the selected agent; this app does not enforce a dollar budget."}

    @app.post("/api/chat/start")
    async def start(body: StartRequest):
        return ChatSession(conversation=[ChatTurn(role="owner", text=body.idea)]).model_dump()

    @app.post("/api/chat")
    async def chat(body: ChatRequest):
        session = body.session.model_copy(update={"result": None})
        added = [ChatTurn(role="owner", text=item.text, asked=item.question) for item in body.answers]
        if body.answer is not None:
            added.append(ChatTurn(role="owner", text=body.answer))
        if added:
            if not all(turn.text.strip() for turn in added):
                return refused(422, "invalid_input", "Enter an answer or correction.")
            if len(session.conversation) + len(added) >= CHAT_TURNS:  # Leave room for the reply.
                return refused(422, "limit", "This conversation has reached its length limit.")
            session.conversation = [*session.conversation, *added]

        def respond(session: ChatSession, usage=None, error: FlowError | None = None) -> dict:
            calls_left = getattr(adapter, "calls_left", None)
            failure = reported(error) if error else None
            if failure and failure["retry"]:
                # A failure that could be retried cannot be once an allowance has run out.
                blocked = spent(session, limits) or (FlowError("server_limit", "") if calls_left == 0 else None)
                if blocked:
                    failure.update(code=blocked.code, next_action=NEXT_ACTIONS[blocked.code], retry=False)
            return {"request_id": body.request_id, "session": session.model_dump(),
                    "usage": usage.model_dump() if usage else None, "error": failure, "server_calls_left": calls_left}

        calls_left = getattr(adapter, "calls_left", None)
        # A question on the last call could never be answered, so that call asks for a result instead.
        last_call = session.calls_used == IDEA_ASSESSMENTS - 1 or calls_left == 1
        provisional = body.provisional or last_call or session.questions_used >= IDEA_QUESTIONS
        try:
            blocked = spent(session, limits)
            if blocked:
                raise blocked
            answer, usage = await adapter.chat(chat_input(session, provisional, calls_left), session.started_at)
        except FlowError as exc:
            if not added or exc.code == "too_long":
                session = body.session  # Nothing was added, so a result that can be saved stays current.
            return respond(session.model_copy(update={"calls_used": session.calls_used + exc.charged()}), error=exc)
        answer = check_reply(answer, session, provisional)
        charged = session.model_copy(update={"calls_used": session.calls_used + 1})
        try:
            session = ChatSession.model_validate({**charged.model_dump(), "result": answer.model_dump(),
                "questions_used": min(IDEA_QUESTIONS, session.questions_used + (answer.question is not None)),
                "conversation": [*session.model_dump()["conversation"], {"role": "assistant", "text": answer.model_dump_json()}]})
        except ValidationError as exc:
            log.warning("Chat reply does not fit the session: %s", failure_detail(exc))
            kept = charged.model_copy(update={"result": None if added else body.session.result})
            return respond(kept, usage, FlowError("invalid_output", "The agent's reply was too long to keep. Your answers are retained."))
        return respond(session, usage)

    app.mount("/", StaticFiles(directory=STATIC, html=True), name="ui")
    return app


app = create_app()
