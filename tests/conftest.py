from __future__ import annotations

import os
from datetime import datetime

# Set BEFORE any smm_ai import — pydantic-settings freezes env values at
# instantiation, so the only reliable place is module load.
os.environ["SMM_DRY_RUN"] = "true"
os.environ["DISABLE_AUTH"] = "true"

import pytest

from smm_ai.models import Trend


@pytest.fixture
def sample_trend() -> Trend:
    return Trend(
        trend_id="TR-TEST",
        title="AI coding agents go mainstream",
        summary="Devs ship more with autonomous coding assistants",
        source="mock",
        score=0.9,
        keywords=["ai", "agents", "developers"],
        timestamp=datetime(2026, 5, 29, 8, 0, 0),
        region="global",
    )
