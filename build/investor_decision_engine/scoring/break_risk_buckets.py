"""Break Risk bucketing for gated sort.

Break Risk follows an inverted convention: higher value = higher fragility.
This is the inverse of Opportunity and Data Confidence where higher = better.

Bucketing thresholds:
  - "low"  : value < 50.0  (low fragility)
  - "mid"  : 50.0 <= value < 75.0  (moderate fragility)
  - "top"  : value >= 75.0  (high fragility)
"""

from typing import Literal

__all__ = ["bucket_break_risk"]


def bucket_break_risk(value: float) -> Literal["low", "mid", "top"]:
    """Bucket a Break Risk score value into a fragility label.

    Args:
        value: Break Risk score in range [0.0, 100.0].
               Higher values indicate greater fragility.

    Returns:
        "low", "mid", or "top" bucket label.
    """
    if value < 50.0:
        return "low"
    if value < 75.0:
        return "mid"
    return "top"
