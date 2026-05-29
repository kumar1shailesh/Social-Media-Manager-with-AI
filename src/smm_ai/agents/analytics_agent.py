from __future__ import annotations

from typing import Iterable

from smm_ai.agents.base import BaseAgent
from smm_ai.models import MetricsRow
from smm_ai.plugins import get_plugin


class AnalyticsAgent(BaseAgent):
    name = "analytics"

    def __init__(self, plugin_name: str = "csv") -> None:
        super().__init__()
        self.plugin = get_plugin("analytics", plugin_name)

    def collect(self, post_ids: Iterable[str] | None = None) -> list[MetricsRow]:
        rows = self.plugin.fetch(post_ids=post_ids)
        self.audit("collected_metrics", {"rows": len(rows)})
        return rows

    @staticmethod
    def engagement_rate(row: MetricsRow) -> float:
        if row.impressions <= 0:
            return 0.0
        return round(
            (row.likes + row.comments + row.shares + row.saves) / row.impressions,
            4,
        )
