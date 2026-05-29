from __future__ import annotations

from smm_ai.models import Post, PostStatus


def test_post_char_count_includes_hashtags():
    p = Post(post_id="P", platform="twitter", body="hello world", hashtags=["#x", "#yy"])
    assert p.char_count() == len("hello world") + len("#x") + 1 + len("#yy") + 1


def test_post_default_status():
    p = Post(post_id="P", platform="twitter", body="hi")
    assert p.status == PostStatus.DRAFT
