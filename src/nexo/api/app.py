from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from nexo.a2a.cards import AGENT_CARDS, handoff_envelope
from nexo.agents.orchestrator import Orchestrator
from nexo.auth import principal_from_token
from nexo.config import ROOT
from nexo.evals.runner import run_evals
from nexo.mcp.server import handle_mcp
from nexo.models import ChatRequest
from nexo.observability.telemetry import telemetry
from nexo.prompts import PromptRegistry

app = FastAPI(title="Nexo Agent Lab", version="0.1.0")
FastAPIInstrumentor.instrument_app(app)

orchestrator = Orchestrator()
prompts = PromptRegistry()
WEB = ROOT / "web"


def _principal(authorization: str | None):
    try:
        return principal_from_token(authorization)
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@app.get("/health")
def health():
    return {"ok": True, "chunks": len(orchestrator.rag.store.chunks), "index": orchestrator.rag.store.index_version}


@app.post("/v1/chat")
def chat(body: ChatRequest, authorization: str | None = Header(default=None)):
    principal = _principal(authorization)
    return orchestrator.run(body.message, principal, body.session_id)


@app.post("/v1/ingest")
def ingest(authorization: str | None = Header(default=None)):
    principal = _principal(authorization)
    if principal.role.value != "admin":
        raise HTTPException(status_code=403, detail="Solo admin reindexa")
    return orchestrator.rag.bootstrap()


@app.get("/v1/lineage")
def lineage(authorization: str | None = Header(default=None)):
    _principal(authorization)
    return orchestrator.rag.lineage


@app.get("/v1/prompts")
def list_prompts(authorization: str | None = Header(default=None)):
    _principal(authorization)
    return prompts.list()


@app.post("/v1/evals/run")
def evals(authorization: str | None = Header(default=None)):
    principal = _principal(authorization)
    if principal.role.value not in {"admin", "compliance"}:
        raise HTTPException(status_code=403, detail="Evals reservadas")
    return run_evals(orchestrator)


@app.get("/v1/metrics")
def metrics(authorization: str | None = Header(default=None)):
    _principal(authorization)
    return telemetry.snapshot()


@app.post("/mcp")
def mcp(payload: dict, authorization: str | None = Header(default=None)):
    try:
        return handle_mcp(orchestrator.tools, payload, authorization)
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@app.get("/a2a/agents")
def agents():
    return AGENT_CARDS


@app.post("/a2a/handoff")
def handoff(payload: dict, authorization: str | None = Header(default=None)):
    _principal(authorization)
    return handoff_envelope(
        payload.get("session_id", "ses_demo"),
        payload.get("target", "compliance"),
        payload.get("reason", "restricted_compliance"),
        payload.get("question", ""),
    )


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


if WEB.exists():
    app.mount("/web", StaticFiles(directory=WEB), name="web")
