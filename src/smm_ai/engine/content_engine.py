from __future__ import annotations

import re
import uuid
from typing import Iterable

from smm_ai.config import brand, load_platforms
from smm_ai.models import AudioTrack, Platform, Post, PostStatus, Trend


class ContentEngine:
    """Generates one or more `Post`s per platform from a trend, brand voice,
    and optional audio track. Uses the configured LLM plugin to draft the
    copy and then runs deterministic post-processing (hashtag dedup,
    platform char-limit trim)."""

    def __init__(self, llm) -> None:
        self.llm = llm
        self._platforms = load_platforms() or {}
        self._brand = brand()

    def draft(
        self,
        trend: Trend,
        platforms: Iterable[Platform],
        audio: AudioTrack | None = None,
        n: int = 1,
    ) -> list[Post]:
        posts: list[Post] = []
        for platform in platforms:
            for _ in range(max(n, 1)):
                posts.append(self._draft_one(trend, platform, audio))
        return posts

    # ─────────────────────────────── internals ─────────────────────────────
    def _draft_one(
        self,
        trend: Trend,
        platform: Platform,
        audio: AudioTrack | None,
    ) -> Post:
        plat_cfg = self._platforms.get(platform) or {}
        system = self._system_prompt(platform, plat_cfg)
        prompt = self._user_prompt(trend, platform, audio, plat_cfg)
        body = self.llm.generate(prompt, system=system).strip()
        body = self._strip_lead_in(body)
        body, hashtags = self._extract_hashtags(body)

        # Cap hashtags + body to platform rules.
        hashtag_limit = int(plat_cfg.get("hashtag_limit", 5))
        hashtags = self._dedupe_hashtags(hashtags, limit=hashtag_limit)
        body = self._fit_body(body, plat_cfg, hashtags)

        return Post(
            post_id=f"P-{uuid.uuid4().hex[:8].upper()}",
            platform=platform,
            body=body,
            hashtags=hashtags,
            audio_track_id=audio.track_id if audio else None,
            trend_id=trend.trend_id,
            status=PostStatus.DRAFT,
        )

    def _system_prompt(self, platform: Platform, plat_cfg: dict) -> str:
        voice = self._brand.get("voice") or "warm, helpful"
        pillars = ", ".join(self._brand.get("pillars") or [])
        banned = ", ".join(self._brand.get("banned_topics") or [])
        emoji_policy = self._brand.get("emoji_policy") or "tasteful"

        return (
            f"You write social media posts for the brand "
            f"{self._brand.get('name') or 'this brand'}. "
            f"Voice: {voice}. Pillars: {pillars}. Avoid: {banned}. "
            f"Emoji policy: {emoji_policy}. Platform: {platform}. "
            f"Tone: {plat_cfg.get('tone', 'neutral')}. "
            f"Char limit: {plat_cfg.get('char_limit', 280)}. "
            "Include 1-3 relevant hashtags inline. Do not use 'Sure! Here's' "
            "preambles — output only the post body."
        )

    def _user_prompt(
        self,
        trend: Trend,
        platform: Platform,
        audio: AudioTrack | None,
        plat_cfg: dict,
    ) -> str:
        bits = [
            f"Trend: {trend.title}",
            f"Trend summary: {trend.summary or '(none)'}",
            f"Trend keywords: {', '.join(trend.keywords) or '(none)'}",
            f"Platform: {platform} (char limit {plat_cfg.get('char_limit', 280)})",
        ]
        if audio:
            bits.append(f"Pair with audio: '{audio.title}' by {audio.artist} ({', '.join(audio.mood)})")
        bits.append("Now write the post.")
        return "\n".join(bits)

    @staticmethod
    def _strip_lead_in(text: str) -> str:
        # Drop common LLM lead-ins like "Sure! Here's..." / "Here you go:".
        return re.sub(
            r"^(sure[,!]?\s*here'?s.*?:|here you go[:!]?|here'?s a post[:!]?)\s*",
            "",
            text,
            flags=re.IGNORECASE,
        ).strip()

    @staticmethod
    def _extract_hashtags(text: str) -> tuple[str, list[str]]:
        hashtags = re.findall(r"#\w+", text)
        body = re.sub(r"\s*#\w+", "", text).strip()
        return body, hashtags

    def _dedupe_hashtags(self, tags: list[str], limit: int) -> list[str]:
        seen: set[str] = set()
        out: list[str] = []
        defaults = self._brand.get("hashtags_default") or []
        for t in list(tags) + list(defaults):
            key = t.lower()
            if key in seen:
                continue
            seen.add(key)
            out.append(t if t.startswith("#") else f"#{t.lstrip('#')}")
            if len(out) >= limit:
                break
        return out

    @staticmethod
    def _fit_body(body: str, plat_cfg: dict, hashtags: list[str]) -> str:
        char_limit = int(plat_cfg.get("char_limit", 280))
        tags_len = sum(len(h) + 1 for h in hashtags)
        budget = max(20, char_limit - tags_len)
        if len(body) <= budget:
            return body
        # Trim on a word boundary if possible.
        trimmed = body[: budget - 1].rsplit(" ", 1)[0].rstrip(",.;:!?-")
        return trimmed + "…"
