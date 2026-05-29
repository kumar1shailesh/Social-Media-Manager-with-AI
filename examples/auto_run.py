"""End-to-end demo: trends -> content -> moderation -> schedule -> dry-run publish.

Run:
    python examples/auto_run.py
"""
from __future__ import annotations

from smm_ai.agents import Orchestrator
from smm_ai.reporters import to_markdown


def main() -> None:
    orch = Orchestrator()
    payload = orch.auto_run(
        platforms=["twitter", "instagram", "linkedin"],
        region="global",
        top_trends=2,
        n_per_platform=1,
    )
    print(to_markdown(payload))


if __name__ == "__main__":
    main()
