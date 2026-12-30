from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


class Role(str, Enum):
    ADVISOR = "advisor"
    ANALYST = "analyst"
    COMPLIANCE = "compliance"
    ADMIN = "admin"


class Classification(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    RESTRICTED = "restricted"


ROLE_CLEARANCE: dict[Role, set[Classification]] = {
    Role.ADVISOR: {Classification.PUBLIC},
    Role.ANALYST: {Classification.PUBLIC, Classification.INTERNAL},
    Role.COMPLIANCE: {Classification.PUBLIC, Classification.INTERNAL, Classification.RESTRICTED},
    Role.ADMIN: {Classification.PUBLIC, Classification.INTERNAL, Classification.RESTRICTED},
}


class Principal(BaseModel):
    user_id: str
    role: Role
    display_name: str


class Document(BaseModel):
    doc_id: str
    title: str
    version: str
    classification: Classification
    source_uri: str
    body: str
    tags: list[str] = Field(default_factory=list)


class Chunk(BaseModel):
    chunk_id: str
    doc_id: str
    title: str
    version: str
    classification: Classification
    source_uri: str
    heading: str
    text: str
    ordinal: int
    ingest_run_id: str
    content_hash: str


class RetrievedChunk(BaseModel):
    chunk: Chunk
    score: float
    retriever: str
    rank: int


class Citation(BaseModel):
    doc_id: str
    chunk_id: str
    title: str
    version: str
    heading: str
    source_uri: str


class ToolCall(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class ToolResult(BaseModel):
    name: str
    ok: bool
    data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    latency_ms: float = 0


class PlanStep(BaseModel):
    kind: str
    detail: str
    tool: ToolCall | None = None
    agent: str | None = None


class TraceEvent(BaseModel):
    state: str
    message: str
    at: datetime = Field(default_factory=utcnow)
    data: dict[str, Any] = Field(default_factory=dict)


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None
    user_id: str | None = None


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    route: str
    citations: list[Citation] = Field(default_factory=list)
    blocked: bool = False
    handoff: str | None = None
    iterations: int = 0
    stop_reason: str = ""
    cost_usd: float = 0
    latency_ms: float = 0
    trace_id: str = ""
    events: list[TraceEvent] = Field(default_factory=list)
    cache_hit: bool = False
