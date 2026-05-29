from __future__ import annotations

from datetime import datetime, time, timedelta

from smm_ai.config import load_schedule_rules
from smm_ai.models import Platform, Post, PostStatus


class Scheduler:
    """Assigns each post the next available optimal slot for its platform.

    Heuristic: pick the next slot from `configs/schedule_rules.yaml`, then
    skip ahead by `min_minutes_between_posts[platform]` for each subsequent
    post on the same channel."""

    def __init__(self, now: datetime | None = None) -> None:
        cfg = load_schedule_rules()
        self.slots: dict[str, dict[str, list[str]]] = cfg.get("slots") or {}
        self.min_gap: dict[str, int] = cfg.get("min_minutes_between_posts") or {}
        self._last: dict[str, datetime] = {}
        self.now = now or datetime.now()

    def schedule(self, posts: list[Post]) -> list[Post]:
        for post in posts:
            if post.status == PostStatus.BLOCKED:
                continue
            slot = self._next_slot(post.platform, self.now)
            self._last[post.platform] = slot
            post.scheduled_at = slot
            post.status = PostStatus.SCHEDULED
        return posts

    def _next_slot(self, platform: Platform, base: datetime) -> datetime:
        last = self._last.get(platform, base - timedelta(days=1))
        gap_min = int(self.min_gap.get(platform, 60))
        earliest = max(base, last + timedelta(minutes=gap_min))

        cfg = self.slots.get(platform) or {}
        candidate = earliest
        for _ in range(14):       # search up to two weeks
            day_key = "weekend" if candidate.weekday() >= 5 else "weekday"
            for hhmm in cfg.get(day_key, []) or []:
                hh, mm = (int(x) for x in hhmm.split(":"))
                slot = candidate.replace(hour=hh, minute=mm, second=0, microsecond=0)
                if slot >= earliest:
                    return slot
            candidate = (candidate + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        # Fallback if config is empty: just respect the gap.
        return earliest
