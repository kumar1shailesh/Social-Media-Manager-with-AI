from __future__ import annotations

from smm_ai.engine import ModerationEngine
from smm_ai.models import Post
from smm_ai.plugins import get_plugin


def _moderator():
    return ModerationEngine(get_plugin("moderation", "rule_based"))


def test_clean_post_allowed():
    v = _moderator().check(Post(post_id="P", platform="twitter", body="A friendly hello to creators."))
    assert v.allowed and v.severity == "ok"


def test_banned_phrase_blocked():
    p = Post(post_id="P", platform="twitter", body="Buy now and get 50% off!")
    v = _moderator().check(p)
    assert not v.allowed
    assert p.status.value == "blocked"


def test_banned_topic_blocked():
    p = Post(post_id="P", platform="twitter", body="A heated take on politics today.")
    v = _moderator().check(p)
    assert not v.allowed
    assert any("politics" in i for i in v.issues)


def test_empty_post_blocked():
    v = _moderator().check(Post(post_id="P", platform="twitter", body="   "))
    assert not v.allowed
