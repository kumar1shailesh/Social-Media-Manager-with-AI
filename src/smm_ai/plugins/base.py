from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Iterable

from smm_ai.models import (
    AudioTrack,
    MetricsRow,
    ModerationVerdict,
    Post,
    PublishResult,
    Trend,
)


class LLMPlugin(ABC):
    name: str = "base_llm"

    @abstractmethod
    def generate(self, prompt: str, system: str | None = None) -> str: ...


class TrendPlugin(ABC):
    name: str = "base_trends"

    @abstractmethod
    def fetch(self, region: str = "global", top_k: int = 10) -> list[Trend]: ...


class AudioPlugin(ABC):
    name: str = "base_audio"

    @abstractmethod
    def fetch(self, mood: str | None = None, top_k: int = 10) -> list[AudioTrack]: ...


class PublisherPlugin(ABC):
    name: str = "base_publisher"
    supports_platforms: tuple[str, ...] = ()

    @abstractmethod
    def publish(self, post: Post) -> PublishResult: ...


class ModerationPlugin(ABC):
    name: str = "base_moderation"

    @abstractmethod
    def check(self, post: Post) -> ModerationVerdict: ...


class AnalyticsPlugin(ABC):
    name: str = "base_analytics"

    @abstractmethod
    def fetch(self, post_ids: Iterable[str] | None = None) -> list[MetricsRow]: ...
