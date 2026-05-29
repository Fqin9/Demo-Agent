from __future__ import annotations

import asyncio
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from server.agent import Agent
from server.tools.registry import list_tools


ROOT_DIR = Path(__file__).resolve().parents[1]
CLIENT_DIR = ROOT_DIR / "client"
CLIENT_DIST_DIR = CLIENT_DIR / "dist"
STATIC_CLIENT_DIR = CLIENT_DIST_DIR if CLIENT_DIST_DIR.exists() else CLIENT_DIR


class SessionCreateRequest(BaseModel):
    title: str | None = Field(default=None, max_length=80)


class SessionInfo(BaseModel):
    session_id: str
    title: str
    created_at: str
    updated_at: str
    message_count: int


class ChatMessageResponse(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: str | None = None


class ToolStepResponse(BaseModel):
    index: int
    tool: str
    arguments: dict[str, Any]
    reason: str
    observation: str
    raw_response: str


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    steps: list[ToolStepResponse]
    stopped_by_limit: bool


class HealthResponse(BaseModel):
    status: str
    tools: int


@dataclass(slots=True)
class ChatSession:
    session_id: str
    title: str
    agent: Agent
    created_at: datetime
    updated_at: datetime
    history: list[dict[str, str]]

    def to_info(self) -> SessionInfo:
        return SessionInfo(
            session_id=self.session_id,
            title=self.title,
            created_at=self.created_at.isoformat(),
            updated_at=self.updated_at.isoformat(),
            message_count=len(self.history),
        )


app = FastAPI(title="Demo-Agent", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

_sessions: dict[str, ChatSession] = {}
_session_lock = asyncio.Lock()


def _now() -> datetime:
    return datetime.now(UTC)


def _default_title(message: str | None = None) -> str:
    if not message:
        return "新会话"
    compact = " ".join(message.split())
    return compact[:28] or "新会话"


async def _create_session(title: str | None = None) -> ChatSession:
    async with _session_lock:
        session_id = uuid.uuid4().hex
        created_at = _now()
        session = ChatSession(
            session_id=session_id,
            title=title or "新会话",
            agent=Agent(),
            created_at=created_at,
            updated_at=created_at,
            history=[],
        )
        _sessions[session_id] = session
        return session


async def _get_session(session_id: str | None, message: str | None = None) -> ChatSession:
    if session_id:
        session = _sessions.get(session_id)
        if session:
            return session
        raise HTTPException(status_code=404, detail="Session not found")

    return await _create_session(_default_title(message))


@app.get("/api/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok", tools=len(list_tools()))


@app.get("/api/tools")
async def tools() -> list[dict[str, Any]]:
    return list_tools()


@app.get("/api/sessions", response_model=list[SessionInfo])
async def list_sessions() -> list[SessionInfo]:
    sessions = sorted(_sessions.values(), key=lambda item: item.updated_at, reverse=True)
    return [session.to_info() for session in sessions]


@app.post("/api/sessions", response_model=SessionInfo)
async def create_session(request: SessionCreateRequest) -> SessionInfo:
    session = await _create_session(request.title)
    return session.to_info()


@app.get("/api/sessions/{session_id}/messages", response_model=list[ChatMessageResponse])
async def get_session_messages(session_id: str) -> list[ChatMessageResponse]:
    session = _sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return [ChatMessageResponse(**message) for message in session.history]


@app.delete("/api/sessions/{session_id}")
async def delete_session(session_id: str) -> dict[str, bool]:
    async with _session_lock:
        if session_id not in _sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        del _sessions[session_id]
    return {"ok": True}


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    session = await _get_session(request.session_id, request.message)

    try:
        result = await session.agent.run(request.message)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    session.updated_at = _now()
    if session.title == "新会话":
        session.title = _default_title(request.message)
    session.history.append({"role": "user", "content": request.message})
    session.history.append({"role": "assistant", "content": result.answer})

    return ChatResponse(
        session_id=session.session_id,
        answer=result.answer,
        steps=[ToolStepResponse(**step.to_dict()) for step in result.steps],
        stopped_by_limit=result.stopped_by_limit,
    )


if STATIC_CLIENT_DIR.exists():
    app.mount("/", StaticFiles(directory=STATIC_CLIENT_DIR, html=True), name="client")
