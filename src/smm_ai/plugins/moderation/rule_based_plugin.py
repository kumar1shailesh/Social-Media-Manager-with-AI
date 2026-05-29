from __future__ import annotations

import re

from smm_ai.config import brand, load_content_policy
from smm_ai.models import ModerationVerdict, Post
from smm_ai.plugins.base import ModerationPlugin
from smm_ai.plugins.registry import register_plugin


class RuleBasedModerationPlugin(ModerationPlugin):
    """Cheap rule-based moderation: banned phrases, banned topics, profanity,
    brand-excluded keywords. Replace with a real classifier (Detoxify,
    OpenAI Moderation, Perspective API) by writing a sibling plugin."""

    name = "rule_based"

    def __init__(self) -> None:
        policy = load_content_policy()
        self.banned_phrases = [p.lower() for p in policy.get("banned_phrases") or []]
        self.banned_topics = [t.lower() for t in policy.get("banned_topics") or []]
        self.profanity = [w.lower() for w in (policy.get("profanity") or {}).get("word_list") or []]
        self.brand_banned = [t.lower() for t in (brand().get("banned_topics") or [])]

    def check(self, post: Post) -> ModerationVerdict:
        body = (post.body or "").lower()
        issues: list[str] = []
        severity = "ok"

        for phrase in self.banned_phrases:
            if phrase in body:
                issues.append(f"banned phrase: '{phrase}'")
                severity = "block"

        # Word-boundary match keeps "hello" from matching "hell".
        for word in self.profanity:
            if re.search(rf"\b{re.escape(word)}\b", body):
                issues.append(f"profanity: '{word}'")
                severity = "block"

        for topic in self.banned_topics + self.brand_banned:
            if topic and topic in body:
                issues.append(f"banned topic: '{topic}'")
                severity = "block"

        if not body.strip():
            issues.append("empty post body")
            severity = "block"

        return ModerationVerdict(
            allowed=severity != "block",
            severity=severity,
            issues=issues,
        )


register_plugin("moderation", "rule_based", RuleBasedModerationPlugin)
