from __future__ import annotations

from smm_ai.config import settings
from smm_ai.models import Post, PublishResult
from smm_ai.plugins.base import PublisherPlugin
from smm_ai.plugins.registry import register_plugin


class TwitterPublisherPlugin(PublisherPlugin):
    """Twitter / X publisher.

    Real posting requires `TWITTER_BEARER_TOKEN` plus `tweepy>=4.14`. If
    either is missing, this plugin falls back to a clear error response so
    the orchestrator can route to a safer path.
    """

    name = "twitter"
    supports_platforms = ("twitter",)

    def publish(self, post: Post) -> PublishResult:
        if post.platform != "twitter":
            return PublishResult(
                post_id=post.post_id, platform=post.platform, success=False,
                error="twitter publisher refusing non-twitter post",
            )
        if not settings.twitter_bearer_token:
            return PublishResult(
                post_id=post.post_id, platform=post.platform, success=False,
                error="TWITTER_BEARER_TOKEN missing — falling back. Use dry_run for safe demos.",
            )
        try:
            import tweepy  # lazy
        except ImportError:
            return PublishResult(
                post_id=post.post_id, platform=post.platform, success=False,
                error="tweepy not installed",
            )

        text = (post.body + " " + " ".join(post.hashtags)).strip()
        try:
            client = tweepy.Client(bearer_token=settings.twitter_bearer_token)
            resp = client.create_tweet(text=text[:280])
            tweet_id = str(resp.data.get("id"))
            return PublishResult(
                post_id=post.post_id, platform="twitter", success=True,
                remote_id=tweet_id, url=f"https://x.com/i/web/status/{tweet_id}",
            )
        except Exception as exc:
            return PublishResult(
                post_id=post.post_id, platform="twitter", success=False, error=str(exc),
            )


register_plugin("publisher", "twitter", TwitterPublisherPlugin)
