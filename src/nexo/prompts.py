from __future__ import annotations

from pathlib import Path

from nexo.config import settings


class PromptRegistry:
    """Versionamiento de prompts y plantillas de contexto.

    Un equipo consumidor pide `answer@v1`. Si cambias el tono o las reglas
    de citación, publicas `v2` y dejas `v1` para no romper evals.
    """

    def __init__(self, root: Path | None = None) -> None:
        self.root = root or settings.prompts_dir

    def get(self, name: str, version: str = "v1") -> str:
        path = self.root / name / f"{version}.md"
        return path.read_text(encoding="utf-8")

    def render(self, name: str, version: str = "v1", **kwargs: str) -> str:
        template = self.get(name, version)
        for key, value in kwargs.items():
            template = template.replace("{{" + key + "}}", value)
        return template

    def list(self) -> list[dict[str, str]]:
        items = []
        for path in sorted(self.root.glob("*/*.md")):
            items.append({"name": path.parent.name, "version": path.stem, "path": str(path.relative_to(self.root))})
        return items
