# Writing a plugin

Every external surface in the platform is a registered plugin. The contract
for each category is in [src/smm_ai/plugins/base.py](../src/smm_ai/plugins/base.py).
Plugin modules under `src/smm_ai/plugins/<category>/` are auto-discovered.

## Three lines to register

```python
from smm_ai.plugins import PublisherPlugin, register_plugin
from smm_ai.models import Post, PublishResult


class MyPublisher(PublisherPlugin):
    name = "mine"
    supports_platforms = ("twitter",)

    def publish(self, post: Post) -> PublishResult:
        ...
        return PublishResult(post_id=post.post_id, platform=post.platform, success=True)


register_plugin("publisher", "mine", MyPublisher)
```

Then set `plugins.publisher: mine` in `configs/default.yaml`. The registry
discovery walks each `plugins/<category>/` package at first use and imports
every module, which triggers your `register_plugin(...)` call.

## Plugin contracts

| Category | Interface |
| --- | --- |
| `LLMPlugin` | `generate(prompt: str, system: str | None = None) -> str` |
| `TrendPlugin` | `fetch(region: str = "global", top_k: int = 10) -> list[Trend]` |
| `AudioPlugin` | `fetch(mood: str | None = None, top_k: int = 10) -> list[AudioTrack]` |
| `PublisherPlugin` | `publish(post: Post) -> PublishResult` |
| `ModerationPlugin` | `check(post: Post) -> ModerationVerdict` |
| `AnalyticsPlugin` | `fetch(post_ids: Iterable[str] | None = None) -> list[MetricsRow]` |

## Open-source data sources baked in

- **Reddit** via PRAW — set `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET`.
- **Google Trends** via `pytrends` — unofficial, rate-limited; consider a
  proxy in production.
- **CSV** — for offline demos, tests, and bring-your-own-source mode.

Add an RSS source by writing a `feedparser`-based plugin. Add a custom
viral-audio source by mirroring the CSV plugin structure.

## Choosing the active plugin

In `configs/default.yaml`:

```yaml
plugins:
  llm: ollama          # ollama | openai | anthropic | mock
  trends: reddit       # reddit | google_trends | csv | mock
  audio: csv
  publisher: dry_run   # dry_run | log | twitter | instagram | linkedin | tiktok | youtube
  moderation: rule_based
  analytics: csv
```

Picks are validated at startup — if the named plugin doesn't exist, the
orchestrator falls back to the safest registered plugin in that category.
