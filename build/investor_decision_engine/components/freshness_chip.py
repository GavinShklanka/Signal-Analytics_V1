"""Freshness chip component.

Displays the age of a data point relative to the capture time.
"""
from typing import Final, Union
from datetime import datetime, timezone
import streamlit as st
from core.payloads import FreshnessMeta

__all__ = ['render_freshness_chip']

# Tiers defined per source spec and instruction
_FRESHNESS_TIER_THRESHOLDS: Final[dict[str, int]] = {
    'fresh': 1,
    'aging': 4,
    'stale': 7,
    'very_stale': 30
}

def render_freshness_chip(meta_or_date: Union[FreshnessMeta, datetime, None], current_time: datetime | None = None) -> None:
    """Renders a freshness pill component indicating the age of the data."""
    if current_time is None:
        current_time = datetime.now(timezone.utc)

    if meta_or_date is None:
        _render_pill("Unavailable", "#4b1113", "#ff6b6b")  # Red-ish
        return

    # Extract target date safely
    target_date = meta_or_date.captured_at if isinstance(meta_or_date, FreshnessMeta) else meta_or_date

    delta = current_time - target_date
    days = delta.days
    hours = delta.total_seconds() // 3600

    # Format the age string
    if hours < 24:
        age_str = f"{int(hours)}h"
    elif days < 7:
        age_str = f"{days}d"
    else:
        weeks = days // 7
        age_str = f"{weeks}w"

    if days <= _FRESHNESS_TIER_THRESHOLDS['fresh']:
        label = f"Fresh · {age_str}"
        bg_color, color = "#0d2b1d", "#4ade80"  # Green
    elif days <= _FRESHNESS_TIER_THRESHOLDS['aging']:
        label = f"Aging · {age_str}"
        bg_color, color = "#2e2e13", "#fde047"  # Yellow
    elif days <= _FRESHNESS_TIER_THRESHOLDS['stale']:
        label = f"Stale · {age_str}"
        bg_color, color = "#3b1e0f", "#fb923c"  # Orange
    else:
        label = f"Very stale · {age_str}"
        bg_color, color = "#4b1113", "#ff6b6b"  # Red

    _render_pill(label, bg_color, color)


def _render_pill(text: str, bg_color: str, color: str) -> None:
    st.markdown(
        f"""
        <span style="background-color: {bg_color}; color: {color}; 
                     border-radius: 9999px; padding: 0.15rem 0.5rem; 
                     font-size: 0.7rem; font-weight: 600; 
                     display: inline-block; vertical-align: middle;">
            {text}
        </span>
        """,
        unsafe_allow_html=True
    )
