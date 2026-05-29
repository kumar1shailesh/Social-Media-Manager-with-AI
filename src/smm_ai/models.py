from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field

Platform = Literal["twitter", "instagram", "linkedin", "tiktok", "youtube"]


class PostStatus(str, Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    FAILED = "failed"
    BLOCKED = "blocked"


class Trend(BaseModel):
    trend_id: str
    title: str
    summary: str = ""
    source: str
    score: float = Field(ge=0.0, le=1.0, default=0.5)
    keywords: list[str] = Field(default_factory=list)
    timestamp: datetime
    region: str = "global"


class AudioTrack(BaseModel):
    track_id: str
    title: str
    artist: str
    duration_sec: int
    source: str
    score: float = Field(ge=0.0, le=1.0, default=0.5)
    mood: list[str] = Field(default_factory=list)
    licensed: bool = True


class Post(BaseModel):
    post_id: str
    platform: Platform
    body: str
    hashtags: list[str] = Field(default_factory=list)
    audio_track_id: str | None = None
    media_urls: list[str] = Field(default_factory=list)
    scheduled_at: datetime | None = None
    status: PostStatus = PostStatus.DRAFT
    trend_id: str | None = None
    moderation_notes: list[str] = Field(default_factory=list)
    publish_result: dict = Field(default_factory=dict)

    def char_count(self) -> int:
        # Hashtags are concatenated to the body at publish time, so include them.
        return len(self.body) + sum(len(h) + 1 for h in self.hashtags)


class ModerationVerdict(BaseModel):
    allowed: bool
    severity: Literal["ok", "warn", "block"] = "ok"
    issues: list[str] = Field(default_factory=list)


class PublishResult(BaseModel):
    post_id: str
    platform: Platform
    success: bool
    remote_id: str | None = None
    url: str | None = None
    error: str | None = None
    dry_run: bool = False


class MetricsRow(BaseModel):
    post_id: str
    platform: Platform
    impressions: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0
    clicks: int = 0
    collected_at: datetime


class Campaign(BaseModel):
    campaign_id: str
    name: str
    platforms: list[Platform]
    pillar: str
    trend_ids: list[str] = Field(default_factory=list)
    post_ids: list[str] = Field(default_factory=list)
    starts_at: datetime
    ends_at: datetime | None = None
