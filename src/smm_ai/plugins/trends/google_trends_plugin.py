from __future__ import annotations

from datetime import datetime, timezone

from smm_ai.models import Trend
from smm_ai.plugins.base import TrendPlugin
from smm_ai.plugins.registry import register_plugin


class GoogleTrendsPlugin(TrendPlugin):
    """Open-source Google Trends source via `pytrends`.

    `pytrends` is unofficial; tune retries, rate-limits, and proxies in
    production. The plugin lazy-imports so this module is safe to load even
    when pytrends is not installed.
    """

    name = "google_trends"

    _REGION_MAP = {"global": "", "IN": "india", "US": "united_states", "GB": "united_kingdom"}

    def fetch(self, region: str = "global", top_k: int = 10) -> list[Trend]:
        try:
            from pytrends.request import TrendReq  # lazy
        except ImportError:
            return []

        try:
            pt = TrendReq(hl="en-US", tz=330)
            geo = self._REGION_MAP.get(region, "")
            df = pt.trending_searches(pn=geo or "united_states")
        except Exception:
            return []

        out: list[Trend] = []
        for i, title in enumerate(df.iloc[:, 0].astype(str).tolist()[:top_k]):
            out.append(Trend(
                trend_id=f"gt-{region}-{i}",
                title=title,
                source=f"google_trends:{region}",
                score=max(0.1, 1.0 - i * 0.05),
                keywords=[w.lower() for w in title.split() if len(w) > 3],
                timestamp=datetime.now(timezone.utc),
                region=region,
            ))
        return out


register_plugin("trends", "google_trends", GoogleTrendsPlugin)
