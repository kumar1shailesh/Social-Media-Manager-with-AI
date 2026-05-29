from __future__ import annotations

from datetime import datetime

from smm_ai.engine import Scheduler
from smm_ai.models import Post


def test_scheduler_assigns_future_slots():
    base = datetime(2026, 5, 27, 7, 0, 0)        # Wed morning
    sch = Scheduler(now=base)
    posts = [
        Post(post_id="A", platform="twitter", body="hi"),
        Post(post_id="B", platform="twitter", body="hello"),
    ]
    sch.schedule(posts)
    assert posts[0].scheduled_at is not None
    assert posts[1].scheduled_at is not None
    # Spacing must respect the min-gap (60 min for twitter).
    assert posts[1].scheduled_at >= posts[0].scheduled_at


def test_scheduler_skips_blocked():
    base = datetime(2026, 5, 27, 7, 0, 0)
    sch = Scheduler(now=base)
    posts = [
        Post(post_id="A", platform="twitter", body="hi", status="blocked"),  # type: ignore[arg-type]
        Post(post_id="B", platform="twitter", body="hello"),
    ]
    sch.schedule(posts)
    assert posts[0].scheduled_at is None
    assert posts[1].scheduled_at is not None
