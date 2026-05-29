from __future__ import annotations

from smm_ai.models import ModerationVerdict, Post
from smm_ai.plugins.base import ModerationPlugin
from smm_ai.plugins.registry import register_plugin


class MockModerationPlugin(ModerationPlugin):
    """Allows every post. Useful when you want to disable moderation entirely
    in a controlled environment (DO NOT use in production)."""

    name = "mock"

    def check(self, post: Post) -> ModerationVerdict:
        return ModerationVerdict(allowed=True, severity="ok", issues=[])


register_plugin("moderation", "mock", MockModerationPlugin)
