# Architecture

```
                  ┌──────── configs/ ─────────┐
                  │ default.yaml platforms    │
                  │ content_policy schedule   │
                  └──────────┬────────────────┘
                             │
                      ┌──────▼──────┐
                      │ Orchestrator │
                      └──────┬──────┘
        ┌─────────┬──────────┼────────────┬──────────┐
        ▼         ▼          ▼            ▼          ▼
    TrendAgent ContentAg PublishingAg AnalyticsAg  (custom)
                  │           │
                  ▼           ▼
        ContentEngine    Scheduler
        AudioEngine     (PublishGate)
        ModerationEng        │
                  │           │
                  └──── plugins ────┘
       llm | trends | audio | publisher | moderation | analytics
```

## End-to-end auto-run

1. `TrendAgent.top(region, top_k)` calls the configured trend plugin and
   ranks results by `score + brand_pillar_fit_bonus`. Trends matching the
   brand's `banned_topics` are dropped.
2. For each surviving trend, `ContentAgent.draft_from_trend(trend, platforms,
   n_per_platform)` runs:
   - `AudioEngine.suggest(trend)` picks a track whose mood matches the
     trend keywords.
   - `ContentEngine.draft(trend, platforms, audio, n)` renders a
     platform-tuned LLM prompt, parses the response, dedupes hashtags up to
     the platform cap, and trims the body to fit char limits.
   - `ModerationEngine.check(post)` runs the configured moderation plugin
     and flips the post to `blocked` on a hard fail.
3. `PublishingAgent.schedule(posts)` picks the next optimal slot per
   platform from `schedule_rules.yaml`, respecting the min-gap.
4. `PublishingAgent.publish_all(posts)` calls the configured publisher —
   but only after the dry-run gate (env var `SMM_DRY_RUN=true` OR
   `configs/default.yaml::dry_run: true` short-circuits to the `dry_run`
   plugin).

## Why two layers (engines + agents)?

- **Engines** are pure stateless transforms. Trivial to unit-test, no
  audit/IO side effects.
- **Agents** are the operational layer — they pick the configured plugin,
  call the engine, and write an audit record. Swapping a plugin never
  touches engine code.

## State and audit

- `audit_log.jsonl` is the system of record: append-only JSON lines, one
  per agent decision (trends fetched, draft batch built, post scheduled,
  post published, metrics collected).
- `publish_log.jsonl` (when the `log` publisher is selected) gives a
  separate, even more granular trail of every dispatched payload.
- The scheduler is currently in-memory. For production, swap to a persistent
  job store (Redis, DynamoDB, Postgres) by writing a sibling Scheduler.
