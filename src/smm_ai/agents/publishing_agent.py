from __future__ import annotations

from smm_ai.agents.base import BaseAgent
from smm_ai.config import is_dry_run
from smm_ai.engine import Scheduler
from smm_ai.models import Post, PostStatus, PublishResult
from smm_ai.plugins import get_plugin


class PublishingAgent(BaseAgent):
    """Owns scheduling + publishing.

    Safety gate: if `is_dry_run()` returns True (env or config), the real
    publisher is bypassed and the dry-run plugin runs instead. This means
    selecting a live publisher in YAML is never enough on its own — the
    operator must also clear the `SMM_DRY_RUN` env var.
    """

    name = "publishing"

    def __init__(self, publisher_name: str = "dry_run") -> None:
        super().__init__()
        self.requested_name = publisher_name
        self.dry_run = is_dry_run()
        effective = "dry_run" if self.dry_run else publisher_name
        self.publisher = get_plugin("publisher", effective)
        self.scheduler = Scheduler()

    def schedule(self, posts: list[Post]) -> list[Post]:
        scheduled = self.scheduler.schedule(posts)
        self.audit("scheduled", {
            "count": len(scheduled),
            "skipped_blocked": sum(1 for p in posts if p.status == PostStatus.BLOCKED),
        })
        return scheduled

    def publish_all(self, posts: list[Post]) -> list[PublishResult]:
        results: list[PublishResult] = []
        for post in posts:
            if post.status == PostStatus.BLOCKED:
                results.append(PublishResult(
                    post_id=post.post_id, platform=post.platform, success=False,
                    error="post blocked by moderation",
                ))
                continue
            result = self.publisher.publish(post)
            post.publish_result = result.model_dump()
            post.status = PostStatus.PUBLISHED if result.success else PostStatus.FAILED
            results.append(result)
            self.audit("published", {
                "post_id": post.post_id,
                "platform": post.platform,
                "success": result.success,
                "dry_run": self.dry_run,
                "remote_id": result.remote_id,
                "error": result.error,
            })
        return results
