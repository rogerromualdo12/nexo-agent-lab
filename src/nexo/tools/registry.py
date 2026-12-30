from __future__ import annotations

from time import perf_counter
from typing import Any, Callable

from nexo.models import Principal, ToolResult
from nexo.observability.telemetry import telemetry
from nexo.tools import banking
from nexo.tools.contracts import ToolContract


class CircuitBreaker:
    def __init__(self, threshold: int = 3) -> None:
        self.threshold = threshold
        self.failures: dict[str, int] = {}
        self.open: set[str] = set()

    def allow(self, name: str) -> bool:
        return name not in self.open

    def success(self, name: str) -> None:
        self.failures[name] = 0

    def fail(self, name: str) -> None:
        self.failures[name] = self.failures.get(name, 0) + 1
        if self.failures[name] >= self.threshold:
            self.open.add(name)


class ToolRegistry:
    def __init__(self, breaker: CircuitBreaker | None = None) -> None:
        self.breaker = breaker or CircuitBreaker()
        self._handlers: dict[str, Callable[..., dict[str, Any]]] = {}
        self.contracts: dict[str, ToolContract] = {}

    def register(self, contract: ToolContract, handler: Callable[..., dict[str, Any]]) -> None:
        self.contracts[contract.name] = contract
        self._handlers[contract.name] = handler

    def list_for(self, principal: Principal) -> list[ToolContract]:
        return [c for c in self.contracts.values() if principal.role in c.allowed_roles]

    def call(self, name: str, principal: Principal, arguments: dict[str, Any]) -> ToolResult:
        started = perf_counter()
        contract = self.contracts.get(name)
        if contract is None:
            return ToolResult(name=name, ok=False, error="Tool desconocida")
        if principal.role not in contract.allowed_roles:
            return ToolResult(name=name, ok=False, error="Permiso denegado")
        if not self.breaker.allow(name):
            return ToolResult(name=name, ok=False, error="Circuit breaker abierto")
        try:
            with telemetry.span("tool.call", tool=name, role=principal.role.value):
                data = self._handlers[name](principal=principal, **arguments)
            self.breaker.success(name)
            return ToolResult(
                name=name,
                ok=True,
                data=data,
                latency_ms=round((perf_counter() - started) * 1000, 2),
            )
        except Exception as exc:  # noqa: BLE001 - el loop debe capturar fallos de tools
            self.breaker.fail(name)
            telemetry.incr("tool_errors")
            return ToolResult(
                name=name,
                ok=False,
                error=str(exc),
                latency_ms=round((perf_counter() - started) * 1000, 2),
            )


def build_registry(breaker: CircuitBreaker | None = None) -> ToolRegistry:
    registry = ToolRegistry(breaker=breaker)

    def fx(principal: Principal, currency: str = "USD", **_: Any) -> dict:
        return banking.get_fx_rate(currency)

    def product(principal: Principal, product_id: str, **_: Any) -> dict:
        return banking.get_product_sheet(product_id, principal.role)

    def ticket(principal: Principal, category: str, summary: str, **_: Any) -> dict:
        return banking.create_ticket(category, summary)

    def case(principal: Principal, case_id: str, **_: Any) -> dict:
        return banking.lookup_case(case_id)

    registry.register(banking.CONTRACTS["get_fx_rate"], fx)
    registry.register(banking.CONTRACTS["get_product_sheet"], product)
    registry.register(banking.CONTRACTS["create_ticket"], ticket)
    registry.register(banking.CONTRACTS["lookup_case"], case)
    return registry
