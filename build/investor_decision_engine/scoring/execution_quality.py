"""Execution Quality advisory.

EQ is a derived advisory signal, not a fundamental score. It combines
snapshot freshness and Data Confidence to advise whether a Radar ranking
is actionable. It is NOT a gating signal — gating is handled by the
Data Confidence gate in the sort key.

Three levels:
  GREEN  — freshness and confidence are good; ranking is actionable
  YELLOW — caution; some staleness or reduced confidence
  RED    — unacceptable freshness or confidence; do not act on ranking
"""

from typing import Literal

from core.payloads import ScorePayload, ScoreStatus

__all__ = ["advise"]


def advise(payload: ScorePayload, snapshot_age_days: int) -> Literal["GREEN", "YELLOW", "RED"]:
    """Return an execution quality advisory level.

    Args:
        payload: The computed ScorePayload for the ticker.
        snapshot_age_days: Age of the snapshot in whole days.

    Returns:
        "GREEN", "YELLOW", or "RED" advisory level.
    """
    dc = payload.data_confidence

    # --- RED conditions (evaluate first) ---
    if snapshot_age_days > 7:
        return "RED"
    if dc.value < 40.0:
        return "RED"
    if dc.status == ScoreStatus.UNAVAILABLE:
        return "RED"

    # --- GREEN conditions ---
    if (
        snapshot_age_days <= 2
        and dc.value >= 60.0
        and dc.status == ScoreStatus.OK
    ):
        return "GREEN"

    # --- YELLOW (fallthrough) ---
    return "YELLOW"
