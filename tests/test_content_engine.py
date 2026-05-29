from __future__ import annotations

from smm_ai.engine import ContentEngine
from smm_ai.plugins import get_plugin


def test_drafts_one_post_per_platform(sample_trend):
    llm = get_plugin("llm", "mock")
    posts = ContentEngine(llm).draft(sample_trend, platforms=["twitter", "instagram"], n=1)
    assert len(posts) == 2
    assert {p.platform for p in posts} == {"twitter", "instagram"}


def test_twitter_post_respects_char_budget(sample_trend):
    llm = get_plugin("llm", "mock")
    posts = ContentEngine(llm).draft(sample_trend, platforms=["twitter"], n=1)
    p = posts[0]
    assert p.char_count() <= 280


def test_default_brand_hashtag_added(sample_trend):
    llm = get_plugin("llm", "mock")
    posts = ContentEngine(llm).draft(sample_trend, platforms=["twitter"], n=1)
    assert any(h.lower() == "#acmestudio" for h in posts[0].hashtags)
