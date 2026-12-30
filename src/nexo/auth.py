from nexo.models import Principal, Role

# Tokens de laboratorio. En un banco real esto sería Entra ID / IAM + RBAC.
API_KEYS: dict[str, Principal] = {
    "demo-advisor": Principal(user_id="u-advisor", role=Role.ADVISOR, display_name="Asesor de canal"),
    "demo-analyst": Principal(user_id="u-analyst", role=Role.ANALYST, display_name="Analista de operaciones"),
    "demo-compliance": Principal(
        user_id="u-compliance", role=Role.COMPLIANCE, display_name="Oficial de cumplimiento"
    ),
    "demo-admin": Principal(user_id="u-admin", role=Role.ADMIN, display_name="Admin de plataforma"),
}


def principal_from_token(token: str | None) -> Principal:
    if not token:
        raise PermissionError("Falta Authorization Bearer")
    raw = token.removeprefix("Bearer ").strip()
    principal = API_KEYS.get(raw)
    if principal is None:
        raise PermissionError("Token inválido")
    return principal
