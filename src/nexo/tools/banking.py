from __future__ import annotations

from nexo.models import Role, new_id
from nexo.tools.contracts import CaseInput, FxInput, ProductInput, TicketInput, ToolContract

FX = {"USD": 3.72, "EUR": 4.05, "PEN": 1.0}
PRODUCTS = {
    "CTA-AHORRO": {
        "name": "Cuenta Ahorro Andino",
        "summary": "Cuenta en soles o dólares, sin mantenimiento si el saldo promedio supera S/ 500.",
        "classification": "public",
    },
    "TC-CLASICA": {
        "name": "Tarjeta Clásica",
        "summary": "Línea inicial sujeta a evaluación. Contracargos según POL-CARD-007.",
        "classification": "internal",
    },
    "CRED-PYME": {
        "name": "Crédito Pyme",
        "summary": "Originación con estados financieros y visita. Detalle en POL-CRED-014.",
        "classification": "internal",
    },
}
CASES = {
    "AML-1042": {
        "status": "en_investigacion",
        "summary": "Depósitos fraccionados bajo umbral en agencia Miraflores. ROS en borrador.",
        "classification": "restricted",
    }
}

CONTRACTS = {
    "get_fx_rate": ToolContract(
        name="get_fx_rate",
        description="Tipo de cambio referencial del día.",
        input_schema=FxInput.model_json_schema(),
        allowed_roles=[Role.ADVISOR, Role.ANALYST, Role.COMPLIANCE, Role.ADMIN],
    ),
    "get_product_sheet": ToolContract(
        name="get_product_sheet",
        description="Ficha de producto autorizada para el rol.",
        input_schema=ProductInput.model_json_schema(),
        allowed_roles=[Role.ADVISOR, Role.ANALYST, Role.COMPLIANCE, Role.ADMIN],
    ),
    "create_ticket": ToolContract(
        name="create_ticket",
        description="Abre un ticket interno. Tiene efecto de lado.",
        input_schema=TicketInput.model_json_schema(),
        allowed_roles=[Role.ANALYST, Role.COMPLIANCE, Role.ADMIN],
        idempotent=False,
        side_effect=True,
    ),
    "lookup_case": ToolContract(
        name="lookup_case",
        description="Consulta un caso AML restringido.",
        input_schema=CaseInput.model_json_schema(),
        allowed_roles=[Role.COMPLIANCE, Role.ADMIN],
    ),
}


def get_fx_rate(currency: str) -> dict:
    payload = FxInput(currency=currency.upper())
    rate = FX.get(payload.currency)
    if rate is None:
        raise ValueError(f"Moneda no soportada: {payload.currency}")
    return {"currency": payload.currency, "pen": rate, "source": "mesa-fx-lab"}


def get_product_sheet(product_id: str, role: Role) -> dict:
    payload = ProductInput(product_id=product_id.upper())
    product = PRODUCTS.get(payload.product_id)
    if not product:
        raise ValueError("Producto no encontrado")
    if product["classification"] == "internal" and role == Role.ADVISOR:
        raise PermissionError("El asesor solo ve fichas públicas")
    return {"product_id": payload.product_id, **product}


def create_ticket(category: str, summary: str) -> dict:
    payload = TicketInput(category=category, summary=summary)
    return {"ticket_id": new_id("tck"), "status": "abierto", **payload.model_dump()}


def lookup_case(case_id: str) -> dict:
    payload = CaseInput(case_id=case_id.upper())
    case = CASES.get(payload.case_id)
    if not case:
        raise ValueError("Caso no encontrado")
    return {"case_id": payload.case_id, **case}
