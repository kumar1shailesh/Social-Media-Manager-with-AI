from __future__ import annotations

from smm_ai.models import AudioTrack
from smm_ai.plugins.base import AudioPlugin
from smm_ai.plugins.registry import register_plugin


class MockAudioPlugin(AudioPlugin):
    name = "mock"

    SAMPLE = [
        ("trk-01", "Sunset Drive",    "Indie Pop",   30, 0.91, ["upbeat", "summer"]),
        ("trk-02", "Tokyo Late Bus",  "City Pop",    45, 0.84, ["chill", "nostalgic"]),
        ("trk-03", "Kettle Boil",     "Lo-fi",       60, 0.72, ["chill", "study"]),
        ("trk-04", "Sneaker Drop",    "Hip-Hop",     30, 0.68, ["hype", "fashion"]),
    ]

    def fetch(self, mood: str | None = None, top_k: int = 10) -> list[AudioTrack]:
        out: list[AudioTrack] = []
        for tid, title, artist, dur, score, moods in self.SAMPLE:
            if mood and mood.lower() not in moods:
                continue
            out.append(AudioTrack(
                track_id=tid, title=title, artist=artist, duration_sec=dur,
                source="mock", score=score, mood=moods, licensed=True,
            ))
        return out[:top_k]


register_plugin("audio", "mock", MockAudioPlugin)
