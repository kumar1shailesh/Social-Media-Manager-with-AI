from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from smm_ai.config import data_settings
from smm_ai.models import Trend
from smm_ai.plugins.base import TrendPlugin
from smm_ai.plugins.registry import register_plugin


def _parse_dt(s: str) -> datetime:
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            continue
    return datetime.fromisoformat(s)


class CSVTrendsPlugin(TrendPlugin):
    """Reads pre-collected trends from a CSV — handy for tests + offline demos."""

    name = "csv"

    def __init__(self) -> None:
        self.path = Path(data_settings().get("trends_path") or "./data/sample_trends.csv")

    def fetch(self, region: str = "global", top_k: int = 10) -> list[Trend]:
        if not self.path.exists():
            return []
        out: list[Trend] = []
        with self.path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row.get("region") and region and region != "global" and row["region"] != region:
                    continue
                out.append(Trend(
                    trend_id=row["trend_id"],
                    title=row["title"],
                    summary=row.get("summary") or "",
                    source=row.get("source") or "csv",
                    score=float(row.get("score") or 0.5),
                    keywords=[k.strip() for k in (row.get("keywords") or "").split(";") if k.strip()],
                    timestamp=_parse_dt(row.get("timestamp") or "2026-05-29"),
                    region=row.get("region") or "global",
                ))
        out.sort(key=lambda t: t.score, reverse=True)
        return out[:top_k]


register_plugin("trends", "csv", CSVTrendsPlugin)
