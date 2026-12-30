from nexo.models import PlanStep, Principal, Role, ToolCall


def plan_for(route: str, query: str, principal: Principal) -> list[PlanStep]:
    """Planner/executor: el planner declara pasos; el executor los corre.

    Separarlos permite poner límites de iteración, reintentos y circuit
    breakers sin mezclarlos con la redacción de la respuesta.
    """
    if route == "fx":
        currency = "USD"
        upper = query.upper()
        for code in ("USD", "EUR", "PEN"):
            if code in upper or (code == "USD" and ("DOLAR" in upper or "DÓLAR" in query.upper())):
                currency = code
                break
        return [
            PlanStep(kind="tool", detail="Consultar tipo de cambio", tool=ToolCall(name="get_fx_rate", arguments={"currency": currency})),
            PlanStep(kind="answer", detail="Redactar con el resultado de la tool"),
        ]
    if route == "product":
        product_id = "CTA-AHORRO"
        upper = query.upper()
        if "TARJETA" in upper or "TC-" in upper:
            product_id = "TC-CLASICA"
        elif "PYME" in upper or "CRED" in upper:
            product_id = "CRED-PYME"
        return [
            PlanStep(kind="tool", detail="Leer ficha de producto", tool=ToolCall(name="get_product_sheet", arguments={"product_id": product_id})),
            PlanStep(kind="retrieve", detail="Buscar política relacionada"),
            PlanStep(kind="answer", detail="Redactar ficha grounded"),
        ]
    if route == "ticket":
        return [
            PlanStep(
                kind="tool",
                detail="Abrir ticket",
                tool=ToolCall(name="create_ticket", arguments={"category": "operaciones", "summary": query[:240]}),
            ),
            PlanStep(kind="answer", detail="Confirmar ticket"),
        ]
    if route == "compliance":
        if principal.role not in {Role.COMPLIANCE, Role.ADMIN}:
            return [
                PlanStep(kind="handoff", detail="El rol no puede ver casos restringidos", agent="compliance"),
            ]
        case_id = "AML-1042"
        for token in query.upper().replace(",", " ").split():
            if token.startswith("AML-"):
                case_id = token
        return [
            PlanStep(kind="tool", detail="Consultar caso", tool=ToolCall(name="lookup_case", arguments={"case_id": case_id})),
            PlanStep(kind="retrieve", detail="Traer política AML visible"),
            PlanStep(kind="answer", detail="Redactar con caso y política"),
        ]
    if route == "smalltalk":
        return [PlanStep(kind="answer", detail="Responder sin RAG")]
    return [
        PlanStep(kind="retrieve", detail="Recuperar políticas visibles", agent="policy"),
        PlanStep(kind="answer", detail="Redactar con citas", agent="policy"),
    ]
