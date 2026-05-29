from __future__ import annotations

import csv
from pathlib import Path

from smm_ai.config import data_settings
from smm_ai.models import AudioTrack
from smm_ai.plugins.base import AudioPlugin
from smm_ai.plugins.registry import register_plugin


class CSVAudioPlugin(AudioPlugin):
    """Local CSV of trending audio. Replace with a real TikTok / Reels source
    by writing a sibling plugin — the engine never sees the data path."""

    name = "csv"

    def __init__(self) -> None:
        self.path = Path(data_settings().get("audio_path") or "./data/sample_audio.csv")

    def fetch(self, mood: str | None = None, top_k: int = 10) -> list[AudioTrack]:
        if not self.path.exists():
            return []
        out: list[AudioTrack] = []
        with self.path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                moods = [m.strip().lower() for m in (row.get("mood") or "").split(";") if m.strip()]
                if mood and mood.lower() not in moods:
                    continue
                out.append(AudioTrack(
                    track_id=row["track_id"],
                    title=row["title"],
                    artist=row["artist"],
                    duration_sec=int(row.get("duration_sec") or 30),
                    source=row.get("source") or "csv",
                    score=float(row.get("score") or 0.5),
                    mood=moods,
                    licensed=str(row.get("licensed", "true")).lower() not in {"0", "false", "no"},
                ))
        out.sort(key=lambda t: t.score, reverse=True)
        return out[:top_k]


register_plugin("audio", "csv", CSVAudioPlugin)
