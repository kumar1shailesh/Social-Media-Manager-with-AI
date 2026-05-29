from __future__ import annotations

import json
import sys
import uuid
from datetime import datetime, timezone

from smm_ai.models import Post, PublishResult
from smm_ai.plugins.base import PublisherPlugin
from smm_ai.plugins.registry import register_plugin


class DryRunPublisherPlugin(PublisherPlugin):
    """Pretends to publish — writes a JSON line to stderr instead. This is the
    default and a deliberate safety net: even when a real publisher is
    selected, the engine's dry-run gate routes here first."""

    name = "dry_run"
    supports_platforms = ("twitter", "instagram", "linkedin", "tiktok", "youtube")

    def publish(self, post: Post) -> PublishResult:
        record = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "post_id": post.post_id,
            "platform": post.platform,
            "body": post.body[:500],
            "hashtags": post.hashtags,
            "audio_track_id": post.audio_track_id,
            "dry_run": True,
        }
        sys.stderr.write(json.dumps(record) + "\n")
        return PublishResult(
            post_id=post.post_id,
            platform=post.platform,
            success=True,
            remote_id=f"dry-{uuid.uuid4().hex[:8]}",
            url=None,
            dry_run=True,
        )


register_plugin("publisher", "dry_run", DryRunPublisherPlugin)
