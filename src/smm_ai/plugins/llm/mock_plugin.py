from __future__ import annotations

from smm_ai.plugins.base import LLMPlugin
from smm_ai.plugins.registry import register_plugin


class MockLLMPlugin(LLMPlugin):
    """Deterministic LLM used for tests and offline demos. Returns a short
    structured echo so engines can be asserted without a live model."""

    name = "mock"

    def generate(self, prompt: str, system: str | None = None) -> str:
        first = next((ln.strip() for ln in prompt.splitlines() if ln.strip()), "(empty)")
        # Emit a faux-post body so content-engine tests see a usable string.
        return f"{first[:160]} #demo"


register_plugin("llm", "mock", MockLLMPlugin)
