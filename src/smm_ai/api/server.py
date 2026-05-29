from __future__ import annotations

from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from pydantic import BaseModel

from smm_ai import __version__
from smm_ai.agents import Orchestrator
from smm_ai.api.auth import require_api_key
from smm_ai.config import load_main_config, settings
from smm_ai.models import Platform, Trend
from smm_ai.plugins import list_plugins
from smm_ai.reporters import to_markdown

api = FastAPI(
    title="Social Media Manager with AI",
    version=__version__,
    description="Plug-and-play SMM platform — trends, AI content, scheduling, publishing.",
)

_ORCH = Orchestrator()


class AutoRunRequest(BaseModel):
    platforms: list[Platform]
    region: str = "global"
    top_trends: int = 3
    n_per_platform: int = 1


class TrendsRequest(BaseModel):
    region: str = "global"
    top_k: int = 5


class DraftRequest(BaseModel):
    trend: Trend
    platforms: list[Platform]
    attach_audio: bool = True
    n_per_platform: int = 1


@api.get("/health")
def health() -> dict:
    return {
        "ok": True,
        "version": __version__,
        "dry_run": _ORCH.publishing_agent.dry_run,
        "plugins": {cat: list_plugins(cat) for cat in (
            "llm", "trends", "audio", "publisher", "moderation", "analytics",
        )},
    }


@api.get("/config")
def config(_=Depends(require_api_key)) -> dict:
    return load_main_config()


@api.post("/trends")
def trends(req: TrendsRequest, _=Depends(require_api_key)) -> dict:
    items = _ORCH.trend_agent.top(region=req.region, top_k=req.top_k)
    return {"trends": [t.model_dump() for t in items]}


@api.post("/content/draft")
def draft(req: DraftRequest, _=Depends(require_api_key)) -> dict:
    posts = _ORCH.content_agent.draft_from_trend(
        req.trend,
        platforms=req.platforms,
        attach_audio=req.attach_audio,
        n_per_platform=req.n_per_platform,
    )
    return {"posts": [p.model_dump() for p in posts]}


@api.post("/auto/run")
def auto_run(req: AutoRunRequest, _=Depends(require_api_key)) -> dict:
    if not req.platforms:
        raise HTTPException(status_code=400, detail="platforms list is empty")
    return _ORCH.auto_run(
        platforms=req.platforms,
        region=req.region,
        top_trends=req.top_trends,
        n_per_platform=req.n_per_platform,
    )


@api.post("/auto/run.md", response_class=PlainTextResponse)
def auto_run_md(req: AutoRunRequest, _=Depends(require_api_key)) -> str:
    return to_markdown(_ORCH.auto_run(
        platforms=req.platforms,
        region=req.region,
        top_trends=req.top_trends,
        n_per_platform=req.n_per_platform,
    ))


@api.get("/analytics")
def analytics(_=Depends(require_api_key)) -> dict:
    rows = _ORCH.collect_metrics()
    return {"rows": [r.model_dump() for r in rows]}


@api.get("/", response_class=HTMLResponse)
def dashboard() -> str:
    return _DASHBOARD


_DASHBOARD = """\
<!doctype html><html><head><title>SMM AI</title>
<style>
 body { font-family: system-ui, sans-serif; max-width: 760px; margin: 40px auto; color: #222; }
 code { background: #f4f4f4; padding: 2px 6px; border-radius: 4px; }
 ul { line-height: 1.7; } h1 { margin-bottom: 0; } small { color: #888; }
</style></head>
<body>
<h1>Social Media Manager with AI</h1>
<small>API up. Swagger at <a href="/docs">/docs</a>.</small>
<h2>Endpoints</h2>
<ul>
 <li><code>POST /trends</code> — top trends from the configured plugin</li>
 <li><code>POST /content/draft</code> — draft posts for a given trend</li>
 <li><code>POST /auto/run</code> — trends → content → schedule → publish (dry-run by default)</li>
 <li><code>POST /auto/run.md</code> — Markdown report</li>
 <li><code>GET  /analytics</code> — post-level metrics from the analytics plugin</li>
 <li><code>GET  /health</code>, <code>GET /config</code></li>
</ul>
<p>All POSTs require <code>X-Api-Key</code>. <code>SMM_DRY_RUN=true</code> keeps every publisher in dry-run mode regardless of plugin choice.</p>
</body></html>
"""


def main() -> None:
    import uvicorn

    uvicorn.run("smm_ai.api.server:api", host=settings.host, port=settings.port)


if __name__ == "__main__":
    main()
