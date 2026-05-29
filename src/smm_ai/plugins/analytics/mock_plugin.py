from __future__ import annotations

from datetime import datetime, timezone
from typing import Iterable

from smm_ai.models import MetricsRow
from smm_ai.plugins.base import AnalyticsPlugin
from smm_ai.plugins.registry import register_plugin


class MockAnalyticsPlugin(AnalyticsPlugin):
    name = "mock"

    def fetch(self, post_ids: Iterable[str] | None = None) -> list[MetricsRow]:
        now = datetime.now(timezone.utc)
        ids = list(post_ids) if post_ids else ["P-1", "P-2"]
        return [
            MetricsRow(
                post_id=pid, platform="twitter",
                impressions=1000 + i * 200, likes=80 + i * 5, comments=4,
                shares=2, saves=0, clicks=20 + i, collected_at=now,
            )
            for i, pid in enumerate(ids)
        ]


register_plugin("analytics", "mock", MockAnalyticsPlugin)
