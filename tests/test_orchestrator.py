from __future__ import annotations

from smm_ai.agents import Orchestrator
from smm_ai.models import PostStatus


def test_auto_run_end_to_end():
    orch = Orchestrator()
    out = orch.auto_run(
        platforms=["twitter", "linkedin"],
        region="global",
        top_trends=2,
        n_per_platform=1,
    )
    assert out["dry_run"] is True              # forced by conftest fixture
    assert len(out["trends"]) >= 1
    assert len(out["posts"]) >= 2
    # Every non-blocked post must have a schedule slot AND a publish result.
    posts = out["posts"]
    results_by_id = {r["post_id"]: r for r in out["results"]}
    for p in posts:
        if p["status"] == PostStatus.BLOCKED.value:
            continue
        assert p["scheduled_at"] is not None
        assert p["post_id"] in results_by_id
        assert results_by_id[p["post_id"]]["dry_run"] is True


def test_trend_engine_filters_banned_topics():
    orch = Orchestrator()
    items = orch.trend_agent.top(region="global", top_k=10)
    titles_lower = [t.title.lower() for t in items]
    # The CSV ships a "politics" trend (TR-007); brand bans politics → must be filtered.
    assert not any("politics" in t for t in titles_lower)
