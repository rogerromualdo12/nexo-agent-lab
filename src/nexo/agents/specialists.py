from nexo.models import RetrievedChunk, ToolResult


def render_answer(
    route: str,
    query: str,
    chunks: list[RetrievedChunk],
    tool_results: list[ToolResult],
    memory: str,
) -> str:
    """Subagente redactor. En un sistema real aquí entra el LLM con answer@v1.

    El modelo local arma una respuesta extractiva para que el grounding
    y las citas se puedan evaluar sin API.
    """
    if route == "smalltalk":
        return "Hola. Soy Nexo, el andamiaje interno de Banco Andino. Puedo consultar políticas, productos y tipo de cambio."

    parts: list[str] = []
    for result in tool_results:
        if not result.ok:
            parts.append(f"La tool {result.name} no pudo completarse: {result.error}.")
            continue
        if result.name == "get_fx_rate":
            parts.append(
                f"El tipo de cambio referencial de {result.data['currency']} es {result.data['pen']} PEN."
            )
        elif result.name == "get_product_sheet":
            parts.append(f"{result.data['name']}: {result.data['summary']}")
        elif result.name == "create_ticket":
            parts.append(f"Abrí el ticket {result.data['ticket_id']} en estado {result.data['status']}.")
        elif result.name == "lookup_case":
            parts.append(
                f"Caso {result.data['case_id']} ({result.data['status']}): {result.data['summary']}"
            )

    if chunks:
        lead = chunks[0].chunk
        excerpt = lead.text.replace("\n", " ")
        if len(excerpt) > 320:
            excerpt = excerpt[:317] + "..."
        parts.append(f"{excerpt} [{lead.doc_id} {lead.version}]")
        same_doc = next((item.chunk for item in chunks[1:] if item.chunk.doc_id == lead.doc_id), None)
        if same_doc:
            parts.append(f"También aplica {same_doc.heading} [{same_doc.doc_id} {same_doc.version}].")
    elif route == "policy":
        parts.append("No encontré evidencia visible para tu rol. No voy a inventar el procedimiento.")

    return " ".join(parts).strip()
