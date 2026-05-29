from __future__ import annotations

from datetime import datetime, timezone

from smm_ai.models import Trend
from smm_ai.plugins.base import TrendPlugin
from smm_ai.plugins.registry import register_plugin


class MockTrendsPlugin(TrendPlugin):
    """Deterministic in-memory trends — handy for unit tests."""

    name = "mock"

    SAMPLE = [
        ("ai coding agents go mainstream", 0.92, ["ai", "agents", "developers"]),
        ("retro film aesthetic revival",   0.85, ["film", "retro", "design"]),
        ("city pop weekend listening",      0.79, ["music", "citypop"]),
        ("low-stakes outdoor microhabits",  0.71, ["wellness", "outdoors"]),
        ("home espresso obsession",          0.66, ["coffee", "espresso"]),
    ]

    def fetch(self, region: str = "global", top_k: int = 10) -> list[Trend]:
        now = datetime.now(timezone.utc)
        return [
            Trend(
                trend_id=f"mock-{i}",
                title=title,
                source="mock",
                score=score,
                keywords=kws,
                timestamp=now,
                region=region,
            )
            for i, (title, score, kws) in enumerate(self.SAMPLE[:top_k])
        ]


register_plugin("trends", "mock", MockTrendsPlugin)
