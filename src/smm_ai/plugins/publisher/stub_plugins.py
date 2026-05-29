"""Stub publishers for Instagram, LinkedIn, TikTok, YouTube.

These plugins exist so the platform's discovery + selection paths cover every
target. Each refuses to send without explicit credentials AND `SMM_DRY_RUN=false`
in env — see `engine/publisher_engine.py` for the dry-run gate.

Replace each stub with a real implementation when you wire up live posting:

  - instagram   → Meta Graph API (`Instagram Content Publishing`) or instagrapi
  - linkedin    → LinkedIn UGC Post API
  - tiktok      → TikTok Content Posting API (limited; requires app approval)
  - youtube     → YouTube Data API v3 `videos.insert`
"""
from __future__ import annotations

from smm_ai.config import settings
from smm_ai.models import Post, PublishResult
from smm_ai.plugins.base import PublisherPlugin
from smm_ai.plugins.registry import register_plugin


def _stub_response(post: Post, env_value: str | None, plat: str) -> PublishResult:
    if post.platform != plat:
        return PublishResult(
            post_id=post.post_id, platform=post.platform, success=False,
            error=f"{plat} publisher refusing non-{plat} post",
        )
    if not env_value:
        return PublishResult(
            post_id=post.post_id, platform=plat, success=False,
            error=f"{plat.upper()}_ACCESS_TOKEN missing — use dry_run for safe demos.",
        )
    # Real implementation would go here.
    return PublishResult(
        post_id=post.post_id, platform=plat, success=False,
        error=f"{plat} plugin is a stub. Implement the API call in stub_plugins.py.",
    )


class InstagramPublisherPlugin(PublisherPlugin):
    name = "instagram"
    supports_platforms = ("instagram",)

    def publish(self, post: Post) -> PublishResult:
        return _stub_response(post, settings.instagram_access_token, "instagram")


class LinkedInPublisherPlugin(PublisherPlugin):
    name = "linkedin"
    supports_platforms = ("linkedin",)

    def publish(self, post: Post) -> PublishResult:
        return _stub_response(post, settings.linkedin_access_token, "linkedin")


class TikTokPublisherPlugin(PublisherPlugin):
    name = "tiktok"
    supports_platforms = ("tiktok",)

    def publish(self, post: Post) -> PublishResult:
        return _stub_response(post, settings.tiktok_access_token, "tiktok")


class YouTubePublisherPlugin(PublisherPlugin):
    name = "youtube"
    supports_platforms = ("youtube",)

    def publish(self, post: Post) -> PublishResult:
        return _stub_response(post, settings.youtube_access_token, "youtube")


register_plugin("publisher", "instagram", InstagramPublisherPlugin)
register_plugin("publisher", "linkedin",  LinkedInPublisherPlugin)
register_plugin("publisher", "tiktok",    TikTokPublisherPlugin)
register_plugin("publisher", "youtube",   YouTubePublisherPlugin)
