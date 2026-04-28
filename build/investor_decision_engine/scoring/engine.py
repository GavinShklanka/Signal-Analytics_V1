"""Scoring engine orchestrator.

Contract:
  evaluate(bundle, persona) -> ScorePayload

The engine:
  - Runs the three scorers (opportunity, break_risk, data_confidence).
  - Assembles the ScorePayload.
  - Returns immutable.

The engine NEVER combines the three components into a scalar. See
scoring/no_composite_guard.py.
"""
from __future__ import annotations

import functools
from datetime import datetime, timezone
from dataclasses import dataclass

try:
    import streamlit as st
    cache_data = st.cache_data
except ImportError:
    cache_data = functools.lru_cache(maxsize=2048)

from scoring.no_composite_guard import no_composite_return
from core.payloads import ScorePayload, FeatureBundle, ScoreStatus
from core.personas import Persona
from scoring.opportunity import score_opportunity
from scoring.break_risk import score_break_risk
from scoring.data_confidence import score_data_confidence

@dataclass(frozen=True)
class RankedPayload:
    rank: int
    payload: ScorePayload

@no_composite_return
def evaluate(bundle: FeatureBundle, persona: Persona) -> ScorePayload:
    """Evaluates a single feature bundle and returns a ScorePayload."""
    opp = score_opportunity(bundle, persona.id)
    br = score_break_risk(bundle, persona.id)
    dc = score_data_confidence(bundle, persona.id)
    
    return ScorePayload(
        ticker=bundle.ticker,
        persona_id=persona.id,
        opportunity=opp,
        break_risk=br,
        data_confidence=dc,
        computed_at=datetime.now(timezone.utc),
        snapshot_id=bundle.snapshot_id,
    )

def evaluate_universe(bundles: list[FeatureBundle], persona: Persona) -> list[ScorePayload]:
    """Batch wrapper for evaluate()."""
    return [evaluate(b, persona) for b in bundles]

def _dc_tier_priority(status: ScoreStatus) -> int:
    """Lower is better (OK = 0, DEGRADED = 1, UNAVAILABLE = 2)."""
    if status == ScoreStatus.OK:
        return 0
    elif status == ScoreStatus.DEGRADED:
        return 1
    elif status == ScoreStatus.UNAVAILABLE:
        return 2
    return 3

def _br_bucket_priority(value: float) -> int:
    """Lower is better.
    low_risk < 33.33 -> 0
    mid_risk 33.33-66.66 -> 1
    high_risk > 66.66 -> 2
    """
    if value < 33.33:
        return 0
    elif value <= 66.66:
        return 1
    else:
        return 2

def rank_for_radar(payloads: list[ScorePayload]) -> list[RankedPayload]:
    """
    Applies the gated sort:
    1. Data Confidence gate (OK > DEGRADED > UNAVAILABLE)
    2. Break Risk bucket (low < 33.33 > mid 33.33-66.66 > high > 66.66)
    3. Opportunity rank (Opportunity.value descending)
    4. Freshness tiebreak (Opportunity.freshness.captured_at descending)
    """
    def sort_key(p: ScorePayload) -> tuple:
        dc_tier = _dc_tier_priority(p.data_confidence.status)
        br_bucket = _br_bucket_priority(p.break_risk.value)
        opp_value = p.opportunity.value
        # Use simple numeric value for tiebreaks. Higher freshness timestamp is more recent
        # so negated value puts most recent first (descending relative to the sorting order).
        freshness_ts = p.opportunity.freshness.captured_at.timestamp()
        
        return (dc_tier, br_bucket, -opp_value, -freshness_ts)

    sorted_payloads = sorted(payloads, key=sort_key)
    
    return [
        RankedPayload(rank=i + 1, payload=p)
        for i, p in enumerate(sorted_payloads)
    ]
