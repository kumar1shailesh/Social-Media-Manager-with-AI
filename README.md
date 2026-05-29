# Social Media Manager with AI — content → publishing, fully automated

End-to-end **agentic SMM platform**: pulls trending topics, picks viral
trending audio, drafts platform-tuned posts with the configured LLM,
moderates them, schedules them at optimal times, and publishes — all behind
one HTTP API and one CLI. Every external surface (LLM, trends, audio,
publisher, moderation, analytics) is a swappable plugin.

**Open-source first.** Defaults to **Ollama** (`llama3.1:8b`) so a laptop
with no API keys can still run the whole pipeline end-to-end. OpenAI and
Anthropic plugins ship alongside.

**Safe by default.** Publishers run in **dry-run** mode (`SMM_DRY_RUN=true`)
until you explicitly opt out — selecting `twitter` in the config is never
enough on its own. This makes the platform safe to demo, fork, and put in
CI.

## What it does

```
   Trends plugin → TrendEngine ──┐
                                 ├─→ ContentEngine ─→ ModerationEngine ─→ Scheduler ─→ Publisher
   Audio plugin  → AudioEngine ──┘                                                         │
                                                                                          ▼
                                                                                  Analytics plugin
```

| Agent | Job |
| --- | --- |
| `TrendAgent` | Aggregates + ranks trends from the configured source. Drops anything matching the brand's `banned_topics`. |
| `ContentAgent` | Drafts platform-tuned posts (char budget, hashtag rules, tone) via the LLM. Attaches a trending audio track when relevant. Sends every draft through the moderation gate. |
| `PublishingAgent` | Picks optimal slots per platform from `configs/schedule_rules.yaml`, then publishes via the configured publisher — **always through the dry-run gate first**. |
| `AnalyticsAgent` | Pulls post metrics from the analytics plugin and exposes engagement rate per post. |
| `Orchestrator` | One-call pipeline: `auto_run(platforms=[...], region="global", top_trends=3)`. |

## Plugins shipped

| Category | Plugins |
| --- | --- |
| **LLM** | `mock` (deterministic, default for tests), `ollama` (default runtime, open-source local), `openai`, `anthropic` |
| **Trends** | `mock`, `csv` (default), `reddit` (via PRAW), `google_trends` (via pytrends — unofficial) |
| **Audio** | `mock`, `csv` (default) — replace with TikTok/Reels API |
| **Publisher** | `dry_run` (default, safety), `log` (JSONL audit), `twitter` (live with `TWITTER_BEARER_TOKEN`), `instagram` / `linkedin` / `tiktok` / `youtube` (stubs ready for live API wiring) |
| **Moderation** | `rule_based` (default), `mock` (allow-all, dev only) |
| **Analytics** | `csv` (default), `mock` |

Drop a new plugin in 3 lines — see [examples/custom_plugin.py](examples/custom_plugin.py).

## Quickstart

```powershell
git clone https://github.com/kumar1shailesh/Social-Media-Manager-with-AI.git
cd Social-Media-Manager-with-AI
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -e .

# Inspect plugins
smm plugins

# Pull top trends from the configured source (csv by default)
smm trends --top-k 5

# End-to-end auto-run (dry-run, nothing is posted live)
smm run -p twitter -p instagram -p linkedin --top-trends 2 --per-platform 1

# Analytics from the sample metrics CSV
smm analytics

# Start the API
copy .env.example .env             # set SMM_API_KEY
smm-serve                          # http://127.0.0.1:8200/
```

## API

All POSTs require `X-Api-Key: $SMM_API_KEY` unless `DISABLE_AUTH=true`.

| Endpoint | Purpose |
| --- | --- |
| `POST /trends` | Top trends from the configured plugin. |
| `POST /content/draft` | Draft posts for a specific trend + platform list. |
| `POST /auto/run` | Full pipeline: trends → content → schedule → publish. |
| `POST /auto/run.md` | Same, Markdown response. |
| `GET  /analytics` | Post-level metrics. |
| `GET  /health`, `GET /config`, `GET /docs` | Health, active config, Swagger UI. |

## Safety model

1. **`SMM_DRY_RUN=true`** in env forces every publisher to route through
   `dry_run` regardless of plugin choice. Default in the `.env.example`,
   default in the Dockerfile.
2. **Brand `banned_topics`** filter the trend list *before* content
   generation — politics-style trends never reach the LLM.
3. **`ModerationEngine`** scans every draft for banned phrases, profanity,
   and banned topics. Blocked posts get `status=blocked` and the scheduler
   skips them.
4. **Per-platform credentials** must be present *and* `SMM_DRY_RUN=false`
   for a real publisher to fire. Either check missing → fall back safely.
5. **Append-only `audit_log.jsonl`** on every agent decision. Mount on a
   write-only volume in production.

## Configuring

| File | What lives there |
| --- | --- |
| [configs/default.yaml](configs/default.yaml) | Plugin selection, brand voice, agent toggles, dry-run, LLM parameters |
| [configs/platforms.yaml](configs/platforms.yaml) | Per-platform char limits, hashtag caps, tone hints |
| [configs/content_policy.yaml](configs/content_policy.yaml) | Banned phrases, banned topics, profanity list |
| [configs/schedule_rules.yaml](configs/schedule_rules.yaml) | Optimal posting times + min gap between posts |

Everything is hot-pluggable without code changes.

## Tests

```powershell
pytest -q
```

Pytest fixtures force `SMM_DRY_RUN=true` for the whole suite so live
publishers can never fire during CI. The suite covers models, every plugin
category, the content engine, the moderation engine, the scheduler, the
orchestrator's end-to-end pipeline, and every API endpoint.

## Docs

- [docs/architecture.md](docs/architecture.md) — component map + data flow.
- [docs/plugins.md](docs/plugins.md) — write a plugin in three lines.
- [docs/platforms.md](docs/platforms.md) — per-platform formatting rules.
- [docs/safety.md](docs/safety.md) — dry-run, moderation, brand guardrails.
- [docs/api.md](docs/api.md) — endpoint reference.

## License

MIT
