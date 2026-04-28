from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal

@dataclass(frozen=True)
class StalenessThresholds:
    feature_bundle_staleness_seconds: int = field(default=4 * 86400)
    snapshot_staleness_seconds: int = field(default=4 * 86400)
    intraday_context_staleness_seconds: int = field(default=900)  # e.g., 15 minutes

def evaluate_environment(
    snapshot_captured_at: datetime, now: datetime
) -> Literal["tactical_normal", "tactical_degraded", "research_only"]:
    delta_seconds = (now - snapshot_captured_at).total_seconds()
    if delta_seconds <= 2 * 86400:
        return "tactical_normal"
    elif delta_seconds <= 7 * 86400:
        return "tactical_degraded"
    else:
        return "research_only"

def assess_freshness(
    captured_at: datetime, now: datetime, threshold_seconds: int
) -> Literal["fresh", "stale", "unavailable"]:
    delta_seconds = (now - captured_at).total_seconds()
    if delta_seconds <= threshold_seconds:
        return "fresh"
    return "stale"
