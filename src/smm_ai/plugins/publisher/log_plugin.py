from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from smm_ai.models import Post, PublishResult
from smm_ai.plugins.base import PublisherPlugin
from smm_ai.plugins.registry import register_plugin


class LogPublisherPlugin(PublisherPlugin):
    """Append-only JSON-Lines publisher — useful for audit demos and bringing
    your own delivery pipeline."""

    name = "log"
    supports_platforms = ("twitter", "instagram", "linkedin", "tiktok", "youtube")

    def __init__(self, path: str | Path = "./publish_log.jsonl") -> None:
        self.path = Path(path)

    def publish(self, post: Post) -> PublishResult:
        record = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "post_id": post.post_id,
            "platform": post.platform,
            "body": post.body,
            "hashtags": post.hashtags,
            "audio_track_id": post.audio_track_id,
        }
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(record, default=str) + "\n")
        except OSError as exc:
            return PublishResult(
                post_id=post.post_id, platform=post.platform, success=False, error=str(exc)
            )
        return PublishResult(
            post_id=post.post_id, platform=post.platform, success=True,
            remote_id=f"log-{post.post_id}",
        )


register_plugin("publisher", "log", LogPublisherPlugin)
