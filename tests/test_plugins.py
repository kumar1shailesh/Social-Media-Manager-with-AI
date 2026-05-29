from __future__ import annotations

from smm_ai.plugins import get_plugin, list_plugins


def test_all_plugin_categories_discovered():
    assert {"mock", "ollama", "openai", "anthropic"} <= set(list_plugins("llm"))
    assert {"mock", "csv"} <= set(list_plugins("trends"))
    assert {"mock", "csv"} <= set(list_plugins("audio"))
    assert {"dry_run", "log", "twitter", "instagram", "linkedin",
            "tiktok", "youtube"} <= set(list_plugins("publisher"))
    assert {"mock", "rule_based"} <= set(list_plugins("moderation"))
    assert {"mock", "csv"} <= set(list_plugins("analytics"))


def test_mock_llm_roundtrip():
    out = get_plugin("llm", "mock").generate("Hello world", system="be brief")
    assert "Hello world" in out


def test_mock_trends_returns_items():
    out = get_plugin("trends", "mock").fetch(region="global", top_k=5)
    assert len(out) > 0
    assert all(0.0 <= t.score <= 1.0 for t in out)


def test_csv_trends_returns_items():
    out = get_plugin("trends", "csv").fetch(top_k=10)
    assert len(out) > 0


def test_csv_audio_returns_items():
    out = get_plugin("audio", "csv").fetch(top_k=10)
    assert len(out) > 0


def test_dry_run_publisher_marks_dry():
    pub = get_plugin("publisher", "dry_run")
    from smm_ai.models import Post

    res = pub.publish(Post(post_id="P-X", platform="twitter", body="hi"))
    assert res.success and res.dry_run is True


def test_twitter_publisher_without_creds_fails_safely():
    pub = get_plugin("publisher", "twitter")
    from smm_ai.models import Post

    res = pub.publish(Post(post_id="P-X", platform="twitter", body="hi"))
    assert res.success is False
    assert "TWITTER_BEARER_TOKEN" in (res.error or "")
