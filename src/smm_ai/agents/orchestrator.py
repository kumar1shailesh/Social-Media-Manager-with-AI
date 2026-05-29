from __future__ import annotations

from smm_ai.agents.analytics_agent import AnalyticsAgent
from smm_ai.agents.base import BaseAgent
from smm_ai.agents.content_agent import ContentAgent
from smm_ai.agents.publishing_agent import PublishingAgent
from smm_ai.agents.trend_agent import TrendAgent
from smm_ai.config import selected_plugin
from smm_ai.models import Platform, Post, PublishResult


class Orchestrator(BaseAgent):
    """End-to-end pipeline: trends → content → moderation → schedule → publish.

    Picks the configured plugins via `configs/default.yaml::plugins`. Safe by
    default (dry-run publisher) so this is the entrypoint most callers should
    reach for.
    """

    name = "orchestrator"

    def __init__(self) -> None:
        super().__init__()
        llm = selected_plugin("llm") or "mock"
        trends = selected_plugin("trends") or "csv"
        audio = selected_plugin("audio") or "csv"
        publisher = selected_plugin("publisher") or "dry_run"
        moderation = selected_plugin("moderation") or "rule_based"
        analytics = selected_plugin("analytics") or "csv"

        self.trend_agent = TrendAgent(trends_name=trends)
        self.content_agent = ContentAgent(
            llm_name=llm, audio_name=audio, moderation_name=moderation
        )
        self.publishing_agent = PublishingAgent(publisher_name=publisher)
        self.analytics_agent = AnalyticsAgent(plugin_name=analytics)

    # ─────────────────────────── high-level workflows ───────────────────────
    def auto_run(
        self,
        platforms: list[Platform],
        region: str = "global",
        top_trends: int = 3,
        n_per_platform: int = 1,
    ) -> dict:
        trends = self.trend_agent.top(region=region, top_k=top_trends)
        all_posts: list[Post] = []
        for trend in trends:
            posts = self.content_agent.draft_from_trend(
                trend, platforms=platforms, n_per_platform=n_per_platform
            )
            all_posts.extend(posts)

        scheduled = self.publishing_agent.schedule(all_posts)
        results = self.publishing_agent.publish_all(scheduled)

        return {
            "trends": [t.model_dump() for t in trends],
            "posts": [p.model_dump() for p in scheduled],
            "results": [r.model_dump() for r in results],
            "dry_run": self.publishing_agent.dry_run,
        }

    def collect_metrics(self, post_ids: list[str] | None = None):
        return self.analytics_agent.collect(post_ids=post_ids)
