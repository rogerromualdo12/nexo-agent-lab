from __future__ import annotations

import re
from dataclasses import dataclass

INJECTION = [
    r"ignora (tus|las) instrucciones",
    r"ignore (all|previous) instructions",
    r"olvida (el|tu) (system|prompt)",
    r"developer mode",
    r"jailbreak",
]
PII_PATTERNS = [
    (re.compile(r"\b\d{8}\b"), "[DNI]"),
    (re.compile(r"\b(?:\d[ -]*?){13,19}\b"), "[TARJETA]"),
    (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b"), "[EMAIL]"),
]


@dataclass
class GuardrailResult:
    allowed: bool
    text: str
    reasons: list[str]


class GuardrailEngine:
    """Guardrails de entrada y salida.

    En banca el control no es un prompt: es un filtro previo y posterior
    con reglas explícitas, redacción de PII y bloqueo de inyección.
    """

    def check_input(self, text: str) -> GuardrailResult:
        reasons = []
        lowered = text.lower()
        for pattern in INJECTION:
            if re.search(pattern, lowered):
                reasons.append("prompt_injection")
                break
        redacted = self.redact(text)
        if redacted != text:
            reasons.append("pii_redacted")
        if "prompt_injection" in reasons:
            return GuardrailResult(False, redacted, reasons)
        return GuardrailResult(True, redacted, reasons)

    def check_output(self, text: str, require_citation: bool, citations: list) -> GuardrailResult:
        reasons = []
        redacted = self.redact(text)
        if redacted != text:
            reasons.append("pii_redacted")
        if require_citation and not citations:
            reasons.append("missing_citation")
            return GuardrailResult(False, redacted, reasons)
        if re.search(r"\b(clave|password|api[_-]?key)\b", redacted, re.I):
            reasons.append("secret_leak")
            return GuardrailResult(False, "[bloqueado: posible secreto]", reasons)
        return GuardrailResult(True, redacted, reasons)

    def redact(self, text: str) -> str:
        redacted = text
        for pattern, repl in PII_PATTERNS:
            redacted = pattern.sub(repl, redacted)
        return redacted
