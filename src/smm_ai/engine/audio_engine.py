from __future__ import annotations

from smm_ai.models import AudioTrack, Trend


class AudioEngine:
    """Picks a trending audio track that matches the trend's mood / keywords."""

    _KEYWORD_TO_MOOD = {
        "summer": "upbeat",
        "drive": "upbeat",
        "study": "chill",
        "code": "chill",
        "ai": "upbeat",
        "wellness": "chill",
        "outdoors": "chill",
        "fashion": "hype",
        "music": "nostalgic",
    }

    def __init__(self, audio_plugin) -> None:
        self.audio_plugin = audio_plugin

    def suggest(self, trend: Trend, top_k: int = 3) -> list[AudioTrack]:
        mood = None
        words = {w.lower() for w in (trend.keywords or [])}
        words |= {w.lower() for w in trend.title.split()}
        for kw, m in self._KEYWORD_TO_MOOD.items():
            if kw in words:
                mood = m
                break

        tracks = self.audio_plugin.fetch(mood=mood, top_k=top_k * 2)
        if not tracks:
            # Fall back: no mood filter
            tracks = self.audio_plugin.fetch(mood=None, top_k=top_k)
        tracks.sort(key=lambda t: t.score, reverse=True)
        return tracks[:top_k]
