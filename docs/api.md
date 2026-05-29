# HTTP API reference

Auth: every POST requires `X-Api-Key: $SMM_API_KEY` unless
`DISABLE_AUTH=true` is set (local dev only). 401 on bad key, 503 when the
server is running without a key.

## `POST /trends`

```json
{ "region": "global", "top_k": 5 }
```

Response:

```json
{
  "trends": [
    {
      "trend_id": "TR-001",
      "title": "AI coding agents go mainstream",
      "summary": "Devs ship more with autonomous coding assistants",
      "source": "csv",
      "score": 0.93,
      "keywords": ["ai", "agents", "developers"],
      "timestamp": "2026-05-29T08:00:00",
      "region": "global"
    }
  ]
}
```

## `POST /content/draft`

```json
{
  "trend": { ...Trend... },
  "platforms": ["twitter", "instagram"],
  "attach_audio": true,
  "n_per_platform": 1
}
```

Returns one or more `Post` objects, each pre-moderated and either in
`draft` or `blocked` status.

## `POST /auto/run`

```json
{
  "platforms": ["twitter", "instagram", "linkedin"],
  "region": "global",
  "top_trends": 3,
  "n_per_platform": 1
}
```

Response:

```json
{
  "trends": [...],
  "posts":  [...],
  "results": [
    { "post_id": "P-AB12CD34", "platform": "twitter", "success": true,
      "remote_id": "dry-1234", "url": null, "error": null, "dry_run": true }
  ],
  "dry_run": true
}
```

`POST /auto/run.md` returns the same data rendered as Markdown.

## `GET /analytics`

Returns post-level metrics from the configured analytics plugin.

## `GET /health`

```json
{ "ok": true, "version": "0.1.0", "dry_run": true,
  "plugins": { "llm": ["anthropic", "mock", "ollama", "openai"], ... } }
```

## `GET /config`

Returns the active `default.yaml`.

## `GET /`

Tiny HTML dashboard with links to `/docs` (Swagger), endpoint list, plugin
status, and current dry-run state.
