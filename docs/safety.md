# Safety model

This platform can run end-to-end without human review, so the default
posture is defensive — every layer is fail-closed.

## Layer 1 — Dry-run gate

`is_dry_run()` returns `True` if **either**:

- `SMM_DRY_RUN=true` is set in env, **or**
- `dry_run: true` is in `configs/default.yaml`.

When dry-run is on, the `PublishingAgent` replaces the requested publisher
with `dry_run` regardless of YAML selection. The dry-run publisher writes a
JSON line to stderr and returns `success=True` with `dry_run=True`.

Disabling dry-run requires explicitly setting `SMM_DRY_RUN=false` and the
relevant `*_ACCESS_TOKEN` for each live publisher. Half a switch isn't
enough.

## Layer 2 — Brand banned topics

`brand.banned_topics` in `configs/default.yaml` runs in
`TrendEngine.rank` as a hard demote. A "politics" trend never reaches the
content engine because the trend itself is dropped before drafting.

## Layer 3 — Content moderation

The `ModerationEngine` runs every draft through the configured plugin
(`rule_based` by default). The bundled rules cover:

- `content_policy.yaml::banned_phrases` ("buy now", "guaranteed",
  "miracle", "100% safe").
- `content_policy.yaml::banned_topics` (politics, religion, hate, violence,
  adult).
- `content_policy.yaml::profanity.word_list`.
- The brand's own `banned_topics` (typically competitor names).
- Empty body.

A blocked post:
- has its `status` flipped to `blocked`
- carries its moderation reasons on `Post.moderation_notes`
- is skipped by `Scheduler.schedule`
- is returned as a failure in the publish results

## Layer 4 — Credential checks

Each live publisher (`twitter`, `instagram`, `linkedin`, `tiktok`,
`youtube`) refuses to send when its `*_ACCESS_TOKEN` is missing, returning
a structured error instead of throwing. The orchestrator surfaces the error
on `Post.publish_result` so the operator can repro the issue locally.

## Layer 5 — Audit log

Every agent decision writes to `audit_log.jsonl`. The `publish` event
records `success`, `dry_run`, `remote_id`, and any error message — enough
to reconstruct any incident.

## Disabling safety on purpose

For a real launch:

1. `SMM_DRY_RUN=false`
2. Set the platform-specific token in `.env`.
3. Add a CI gate that re-asserts the moderation engine passes on every
   draft before merge.
4. Pin the brand `banned_topics` list in source — never let it drift via
   live config.
