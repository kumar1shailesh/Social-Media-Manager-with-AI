from __future__ import annotations

from typing import Iterable

from smm_ai.agents.base import BaseAgent
from smm_ai.engine import AudioEngine, ContentEngine, ModerationEngine
from smm_ai.models import Platform, Post, Trend
from smm_ai.plugins import get_plugin


class ContentAgent(BaseAgent):
    name = "content"

    def __init__(
        self,
        llm_name: str = "mock",
        audio_name: str = "mock",
        moderation_name: str = "rule_based",
    ) -> None:
        super().__init__()
        self.llm = get_plugin("llm", llm_name)
        self.audio_plugin = get_plugin("audio", audio_name)
        self.moderation_plugin = get_plugin("moderation", moderation_name)
        self.content_engine = ContentEngine(self.llm)
        self.audio_engine = AudioEngine(self.audio_plugin)
        self.moderation_engine = ModerationEngine(self.moderation_plugin)

    def draft_from_trend(
        self,
        trend: Trend,
        platforms: Iterable[Platform],
        attach_audio: bool = True,
        n_per_platform: int = 1,
    ) -> list[Post]:
        audio = None
        if attach_audio:
            tracks = self.audio_engine.suggest(trend, top_k=1)
            audio = tracks[0] if tracks else None

        posts = self.content_engine.draft(
            trend, platforms=platforms, audio=audio, n=n_per_platform
        )
        for p in posts:
            self.moderation_engine.check(p)
        self.audit("draft_batch", {
            "trend_id": trend.trend_id,
            "platforms": list(platforms),
            "count": len(posts),
            "blocked": sum(1 for p in posts if p.status.value == "blocked"),
        })
        return posts
