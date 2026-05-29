"""Custom publisher plugin example — append posts to a Markdown changelog."""
from __future__ import annotations

from pathlib import Path

from smm_ai.models import Post, PublishResult
from smm_ai.plugins import PublisherPlugin, register_plugin


class MarkdownChangelogPublisher(PublisherPlugin):
    name = "md_changelog"
    supports_platforms = ("twitter", "instagram", "linkedin", "tiktok", "youtube")

    def __init__(self, path: str | Path = "./content_changelog.md") -> None:
        self.path = Path(path)

    def publish(self, post: Post) -> PublishResult:
        line = f"- **{post.platform}** [{post.post_id}]: {post.body[:120]}\n"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(line)
        return PublishResult(
            post_id=post.post_id, platform=post.platform, success=True,
            remote_id=f"md-{post.post_id}",
        )


register_plugin("publisher", "md_changelog", MarkdownChangelogPublisher)


if __name__ == "__main__":
    from smm_ai.plugins import list_plugins
    print("publishers:", list_plugins("publisher"))
