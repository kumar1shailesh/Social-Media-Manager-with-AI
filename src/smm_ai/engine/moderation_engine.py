from __future__ import annotations

from smm_ai.models import ModerationVerdict, Post, PostStatus
from smm_ai.plugins.base import ModerationPlugin


class ModerationEngine:
    """Runs every post through the configured moderation plugin. Blocked posts
    have their status flipped to `BLOCKED` and the reasons saved on the post
    so the operator can audit later."""

    def __init__(self, plugin: ModerationPlugin) -> None:
        self.plugin = plugin

    def check(self, post: Post) -> ModerationVerdict:
        verdict = self.plugin.check(post)
        post.moderation_notes = list(verdict.issues)
        if not verdict.allowed:
            post.status = PostStatus.BLOCKED
        return verdict

    def check_batch(self, posts: list[Post]) -> list[ModerationVerdict]:
        return [self.check(p) for p in posts]
