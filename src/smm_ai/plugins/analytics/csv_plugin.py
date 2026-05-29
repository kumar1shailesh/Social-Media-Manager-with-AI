from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path
from typing import Iterable

from smm_ai.models import MetricsRow
from smm_ai.plugins.base import AnalyticsPlugin
from smm_ai.plugins.registry import register_plugin


def _parse_dt(s: str) -> datetime:
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return datetime.fromisoformat(s)


class CSVAnalyticsPlugin(AnalyticsPlugin):
    """Reads post metrics from a CSV. Swap to Meta / X / TikTok analytics APIs
    by writing a sibling plugin."""

    name = "csv"

    def __init__(self, path: str | Path = "./data/sample_metrics.csv") -> None:
        self.path = Path(path)

    def fetch(self, post_ids: Iterable[str] | None = None) -> list[MetricsRow]:
        if not self.path.exists():
            return []
        wanted = set(post_ids) if post_ids else None
        out: list[MetricsRow] = []
        with self.path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if wanted and row["post_id"] not in wanted:
                    continue
                out.append(MetricsRow(
                    post_id=row["post_id"],
                    platform=row["platform"],          # type: ignore[arg-type]
                    impressions=int(row.get("impressions") or 0),
                    likes=int(row.get("likes") or 0),
                    comments=int(row.get("comments") or 0),
                    shares=int(row.get("shares") or 0),
                    saves=int(row.get("saves") or 0),
                    clicks=int(row.get("clicks") or 0),
                    collected_at=_parse_dt(row.get("collected_at") or "2026-05-29"),
                ))
        return out


register_plugin("analytics", "csv", CSVAnalyticsPlugin)
