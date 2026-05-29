from __future__ import annotations

from smm_ai.config import brand
from smm_ai.models import Trend


class TrendEngine:
    """Aggregates trends from one or more trend plugins and ranks them by
    score + brand-pillar fit. Trends matching the brand's banned topics are
    filtered out entirely — they never reach the content engine."""

    def __init__(self, trend_plugin) -> None:
        self.trend_plugin = trend_plugin

    def rank(self, region: str = "global", top_k: int = 5) -> list[Trend]:
        candidates = self.trend_plugin.fetch(region=region, top_k=top_k * 3)
        pillars = [p.lower() for p in (brand().get("pillars") or [])]
        banned = [b.lower() for b in (brand().get("banned_topics") or []) if b]

        def text_of(t: Trend) -> str:
            return f"{t.title} {t.summary} {' '.join(t.keywords)}".lower()

        clean = [t for t in candidates if not any(b in text_of(t) for b in banned)]

        def fit_bonus(t: Trend) -> float:
            text = text_of(t)
            return sum(0.05 for p in pillars if p and p in text)

        return sorted(clean, key=lambda t: t.score + fit_bonus(t), reverse=True)[:top_k]
