from __future__ import annotations

from time import perf_counter

from nexo.agents.planner import plan_for
from nexo.agents.router import route_query
from nexo.agents.specialists import render_answer
from nexo.agents.state import AgentState
from nexo.config import settings
from nexo.guardrails.engine import GuardrailEngine
from nexo.llm.factory import get_llm
from nexo.memory.long_term import LongTermMemory
from nexo.memory.short_term import ShortTermMemory
from nexo.models import ChatResponse, Principal, RetrievedChunk, ToolResult, TraceEvent, new_id
from nexo.observability.telemetry import telemetry
from nexo.prompts import PromptRegistry
from nexo.rag.pipeline import RagPipeline
from nexo.tools.registry import ToolRegistry, build_registry


class Orchestrator:
    """Loop agéntico con máquina de estados, planner/executor, handoffs y parada."""

    def __init__(
        self,
        rag: RagPipeline | None = None,
        tools: ToolRegistry | None = None,
        short_term: ShortTermMemory | None = None,
        long_term: LongTermMemory | None = None,
    ) -> None:
        self.rag = rag or RagPipeline()
        self.tools = tools or build_registry()
        self.short_term = short_term or ShortTermMemory()
        self.long_term = long_term or LongTermMemory(settings.store_dir / "memory.json")
        self.guardrails = GuardrailEngine()
        self.prompts = PromptRegistry()
        self.llm = get_llm()
        if not self.rag.store.chunks:
            self.rag.bootstrap()

    def run(self, message: str, principal: Principal, session_id: str | None = None) -> ChatResponse:
        started = perf_counter()
        session_id = session_id or new_id("ses")
        events: list[TraceEvent] = []
        cost = 0.0
        cache_hit = False
        telemetry.incr("requests")

        def mark(state: AgentState, text: str, **data) -> None:
            events.append(TraceEvent(state=state.value, message=text, data=data))

        with telemetry.span("agent.loop", role=principal.role.value) as span:
            mark(AgentState.RECEIVED, "Consulta recibida")
            inbound = self.guardrails.check_input(message)
            mark(AgentState.GUARD_IN, "Guardrail de entrada", reasons=inbound.reasons)
            if not inbound.allowed:
                telemetry.incr("blocked")
                return self._finish(
                    session_id,
                    "No puedo seguir esa instrucción. Reformula la consulta de negocio.",
                    "blocked",
                    [],
                    True,
                    None,
                    0,
                    "guardrail_input",
                    cost,
                    started,
                    events,
                    span,
                    cache_hit,
                )

            mark(AgentState.LOAD_MEMORY, "Cargar memoria de corto y largo plazo")
            memory = "\n".join(
                part
                for part in [self.short_term.as_context(session_id), self.long_term.as_context(principal.user_id)]
                if part
            )

            route, route_cost = route_query(self.llm, self.prompts, inbound.text, memory)
            cost += route_cost
            mark(AgentState.ROUTE, f"Ruta elegida: {route}", route=route)

            plan = plan_for(route, inbound.text, principal)
            mark(AgentState.PLAN, "Plan generado", steps=[s.kind for s in plan])

            chunks: list[RetrievedChunk] = []
            tool_results: list[ToolResult] = []
            handoff = None
            stop_reason = "plan_completed"
            iterations = 0

            for step in plan:
                if iterations >= settings.max_iterations:
                    stop_reason = "max_iterations"
                    break
                iterations += 1
                mark(AgentState.EXECUTE, f"Paso {iterations}: {step.kind}", detail=step.detail)
                if step.kind == "retrieve":
                    chunks, cache_hit = self.rag.search(inbound.text, principal.role)
                elif step.kind == "tool" and step.tool:
                    result = self.tools.call(step.tool.name, principal, step.tool.arguments)
                    tool_results.append(result)
                    if not result.ok and result.error == "Circuit breaker abierto":
                        stop_reason = "circuit_breaker"
                        break
                elif step.kind == "handoff":
                    handoff = step.agent
                    stop_reason = "handoff"
                    mark(AgentState.HANDOFF, "Handoff a subagente", agent=step.agent)
                    break
                elif step.kind == "answer":
                    stop_reason = "answered"
                    break

            if handoff:
                answer = (
                    "Esta consulta requiere a Cumplimiento. Hice handoff y no revelé contenido restringido. "
                    "Un oficial puede retomarla con el mismo session_id."
                )
                citations = []
            else:
                answer = render_answer(route, inbound.text, chunks, tool_results, memory)
                citations = [
                    citation
                    for citation in (self.rag.citations(chunks) if chunks else [])
                    if citation.doc_id.lower() in answer.lower()
                ]
                require_grounding = route in {"policy", "compliance"} and not any(
                    r.ok and r.name == "lookup_case" for r in tool_results
                )
                mark(AgentState.GROUND, "Verificar grounding")
                if require_grounding and chunks and not self.rag.grounded(answer, chunks):
                    answer = "No pude anclar la respuesta a las fuentes recuperadas. Prefiero no afirmar el procedimiento."
                    citations = []
                    stop_reason = "ungrounded"
                outbound = self.guardrails.check_output(
                    answer,
                    require_citation=require_grounding and bool(chunks),
                    citations=citations,
                )
                mark(AgentState.GUARD_OUT, "Guardrail de salida", reasons=outbound.reasons)
                if not outbound.allowed:
                    telemetry.incr("blocked")
                    answer = "La respuesta fue bloqueada por política de salida."
                    citations = []
                    stop_reason = "guardrail_output"
                else:
                    answer = outbound.text

            mark(AgentState.PERSIST, "Persistir memoria")
            self.short_term.append(session_id, "user", inbound.text)
            self.short_term.append(session_id, "assistant", answer)
            if route == "product":
                self.long_term.remember(principal.user_id, "ultimo_tema", "productos")
            elif route == "policy":
                self.long_term.remember(principal.user_id, "ultimo_tema", "politicas")

            mark(AgentState.DONE, "Loop cerrado", stop_reason=stop_reason)
            return self._finish(
                session_id,
                answer,
                route,
                citations,
                False,
                handoff,
                iterations,
                stop_reason,
                cost,
                started,
                events,
                span,
                cache_hit,
            )

    def _finish(
        self,
        session_id,
        answer,
        route,
        citations,
        blocked,
        handoff,
        iterations,
        stop_reason,
        cost,
        started,
        events,
        span,
        cache_hit,
    ) -> ChatResponse:
        latency = round((perf_counter() - started) * 1000, 2)
        telemetry.incr("latency_ms_sum", latency)
        telemetry.incr("cost_usd", cost)
        ctx = span.get_span_context()
        return ChatResponse(
            session_id=session_id,
            answer=answer,
            route=route,
            citations=citations,
            blocked=blocked,
            handoff=handoff,
            iterations=iterations,
            stop_reason=stop_reason,
            cost_usd=cost,
            latency_ms=latency,
            trace_id=format(ctx.trace_id, "032x"),
            events=events,
            cache_hit=cache_hit,
        )
