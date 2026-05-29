from __future__ import annotations

from smm_ai.agents.base import BaseAgent
from smm_ai.engine import TrendEngine
from smm_ai.models import Trend
from smm_ai.plugins import get_plugin


class TrendAgent(BaseAgent):
    name = "trend"

    def __init__(self, trends_name: str = "mock") -> None:
        super().__init__()
        self.trend_plugin = get_plugin("trends", trends_name)
        self.engine = TrendEngine(self.trend_plugin)

    def top(self, region: str = "global", top_k: int = 5) -> list[Trend]:
        out = self.engine.rank(region=region, top_k=top_k)
        self.audit("trends_fetched", {"region": region, "count": len(out)})
        return out
