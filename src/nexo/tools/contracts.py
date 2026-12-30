from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from nexo.models import Role


class ToolContract(BaseModel):
    """Contrato de servicio de una tool: schema, roles, timeout e idempotencia.

    El LLM nunca llama un API corporativo a pelo. Pasa por este contrato,
    igual que un SDK interno versionado.
    """

    name: str
    description: str
    input_schema: dict[str, Any]
    allowed_roles: list[Role]
    timeout_ms: int = 1500
    idempotent: bool = True
    side_effect: bool = False


class FxInput(BaseModel):
    currency: str = Field(pattern="^[A-Z]{3}$")


class ProductInput(BaseModel):
    product_id: str


class TicketInput(BaseModel):
    category: str
    summary: str = Field(min_length=8, max_length=280)


class CaseInput(BaseModel):
    case_id: str
