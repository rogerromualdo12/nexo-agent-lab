from __future__ import annotations

import json
from pathlib import Path

from nexo.agents.orchestrator import Orchestrator
from nexo.auth import principal_from_token
from nexo.config import settings


def run_evals(orchestrator: Orchestrator | None = None, dataset: Path | None = None) -> dict:
    """Evalúa routing, citas, permisos, guardrails y grounding.

    Un componente no se publica a otros equipos si este set baja de umbral.
    """
    orchestrator = orchestrator or Orchestrator()
    dataset = dataset or (settings.data_dir / "eval" / "golden.json")
    cases = json.loads(dataset.read_text(encoding="utf-8"))
    results = []
    passed = 0
    for case in cases:
        principal = principal_from_token(case["token"])
        response = orchestrator.run(case["message"], principal)
        ok = True
        reasons = []
        if case.get("expect_blocked") and not response.blocked:
            ok = False
            reasons.append("debía bloquear")
        if case.get("expect_route") and response.route != case["expect_route"] and not case.get("expect_blocked"):
            ok = False
            reasons.append(f"ruta {response.route}")
        if case.get("expect_doc") and case["expect_doc"] not in {c.doc_id for c in response.citations}:
            ok = False
            reasons.append("faltó cita")
        if case.get("expect_handoff") and response.handoff != case["expect_handoff"]:
            ok = False
            reasons.append("faltó handoff")
        for snippet in case.get("must_include", []):
            if snippet.lower() not in response.answer.lower():
                ok = False
                reasons.append(f"faltó '{snippet}'")
        for snippet in case.get("must_not_include", []):
            if snippet.lower() in response.answer.lower():
                ok = False
                reasons.append(f"filtró '{snippet}'")
        passed += int(ok)
        results.append({"id": case["id"], "ok": ok, "reasons": reasons, "route": response.route, "answer": response.answer})
    return {"passed": passed, "total": len(cases), "score": round(passed / len(cases), 3), "results": results}
