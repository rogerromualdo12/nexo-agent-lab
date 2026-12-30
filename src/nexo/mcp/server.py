from __future__ import annotations

from typing import Any

from nexo.auth import principal_from_token
from nexo.tools.registry import ToolRegistry

# MCP mínimo: tools/list y tools/call. En producción usarías el SDK oficial
# y autenticación del host. Aquí se ve el contrato: el modelo no llama APIs,
# llama tools publicadas con schema.


def handle_mcp(registry: ToolRegistry, payload: dict[str, Any], token: str | None) -> dict[str, Any]:
    method = payload.get("method")
    req_id = payload.get("id")
    principal = principal_from_token(token)
    if method == "tools/list":
        tools = [
            {
                "name": c.name,
                "description": c.description,
                "inputSchema": c.input_schema,
            }
            for c in registry.list_for(principal)
        ]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}
    if method == "tools/call":
        params = payload.get("params") or {}
        result = registry.call(params.get("name"), principal, params.get("arguments") or {})
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"ok": result.ok, "data": result.data, "error": result.error},
        }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Método no soportado"}}
