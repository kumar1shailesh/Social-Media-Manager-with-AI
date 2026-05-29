from __future__ import annotations

from datetime import datetime, timezone

from smm_ai.config import settings
from smm_ai.models import Trend
from smm_ai.plugins.base import TrendPlugin
from smm_ai.plugins.registry import register_plugin


class RedditTrendsPlugin(TrendPlugin):
    """Reddit hot/rising as a trends source via PRAW.

    Lazy-imports praw so the module loads without it installed. Default
    subreddits cover broad-interest signals; tune in code or wrap in a config
    knob for production use.
    """

    name = "reddit"

    DEFAULT_SUBS = ("popular", "all", "technology", "marketing", "memes")

    def fetch(self, region: str = "global", top_k: int = 10) -> list[Trend]:
        if not settings.reddit_client_id or not settings.reddit_client_secret:
            return []
        try:
            import praw  # lazy
        except ImportError:
            return []

        try:
            reddit = praw.Reddit(
                client_id=settings.reddit_client_id,
                client_secret=settings.reddit_client_secret,
                user_agent=settings.reddit_user_agent,
            )
            reddit.read_only = True
        except Exception:
            return []

        seen: set[str] = set()
        out: list[Trend] = []
        for sub in self.DEFAULT_SUBS:
            try:
                for post in reddit.subreddit(sub).hot(limit=max(top_k, 5)):
                    if post.id in seen:
                        continue
                    seen.add(post.id)
                    score = min(1.0, max(0.0, float(getattr(post, "score", 0)) / 50_000))
                    out.append(Trend(
                        trend_id=f"reddit-{post.id}",
                        title=str(post.title)[:280],
                        summary=str(getattr(post, "selftext", ""))[:500],
                        source=f"reddit:r/{sub}",
                        score=score,
                        keywords=[],
                        timestamp=datetime.fromtimestamp(
                            float(getattr(post, "created_utc", 0)) or 0,
                            tz=timezone.utc,
                        ),
                        region=region,
                    ))
            except Exception:
                continue
            if len(out) >= top_k * 2:
                break
        out.sort(key=lambda t: t.score, reverse=True)
        return out[:top_k]


register_plugin("trends", "reddit", RedditTrendsPlugin)
