from __future__ import annotations

from collections import deque
from contextlib import contextmanager
from time import perf_counter
from typing import Any, Iterator

from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter


class Telemetry:
    """Trazas OpenTelemetry + métricas locales de latencia, costo y cache."""

    def __init__(self) -> None:
        self.exporter = InMemorySpanExporter()
        provider = TracerProvider(resource=Resource.create({"service.name": "nexo-agent-lab"}))
        provider.add_span_processor(SimpleSpanProcessor(self.exporter))
        trace.set_tracer_provider(provider)
        self.tracer = trace.get_tracer("nexo")
        self.metrics: dict[str, float] = {
            "requests": 0,
            "blocked": 0,
            "cache_hits": 0,
            "tool_errors": 0,
            "cost_usd": 0,
            "latency_ms_sum": 0,
        }
        self.recent_spans: deque[dict[str, Any]] = deque(maxlen=200)

    @contextmanager
    def span(self, name: str, **attrs: Any) -> Iterator[Any]:
        started = perf_counter()
        with self.tracer.start_as_current_span(name) as span:
            for key, value in attrs.items():
                span.set_attribute(key, value)
            try:
                yield span
            finally:
                elapsed = (perf_counter() - started) * 1000
                span.set_attribute("latency_ms", round(elapsed, 2))
                ctx = span.get_span_context()
                self.recent_spans.append(
                    {
                        "name": name,
                        "trace_id": format(ctx.trace_id, "032x"),
                        "span_id": format(ctx.span_id, "016x"),
                        "latency_ms": round(elapsed, 2),
                        "attrs": attrs,
                    }
                )

    def incr(self, key: str, value: float = 1) -> None:
        self.metrics[key] = self.metrics.get(key, 0) + value

    def snapshot(self) -> dict[str, Any]:
        requests = max(self.metrics.get("requests", 0), 1)
        return {
            **self.metrics,
            "latency_ms_avg": round(self.metrics.get("latency_ms_sum", 0) / requests, 2),
            "spans": list(self.recent_spans)[-40:],
        }


telemetry = Telemetry()
