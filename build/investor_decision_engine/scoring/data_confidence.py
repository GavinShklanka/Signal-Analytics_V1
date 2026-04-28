from __future__ import annotations

"""Data Confidence scorer — the gatekeeper.

POLARITY CONVENTION: Higher score = more trustworthy data = safer to build a thesis on.
Same direction as Opportunity; opposite direction from Break Risk.

Radar sorts first on this score. Low Data Confidence = the facts may be wrong or
stale = no trustworthy thesis can be built.

This scorer reads freshness timestamps, source metadata, and schema coverage.
It does NOT read Opportunity or Break Risk outputs.

See streamlit_plan.pdf §5.1 for architectural contract.
"""

import re
import yaml
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Final, List, Dict, Literal, Optional

from core.payloads import (
    FeatureBundle, ScoreComponent, Driver, FreshnessMeta, ScoreStatus,
    FundamentalsBlock, PriceActionBlock, ValuationBlock, QualityBlock,
)
from core.personas import Persona, get_persona

# ---------------------------------------------------------------------------
# Weight profile — loaded from YAML (all 1.0 for interface symmetry per spec L16)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class DataConfidenceWeights:
    freshness_weight: float
    completeness_weight: float
    source_reliability_weight: float
    cross_source_weight: float
    filing_recency_weight: float


def _load_dc_weights() -> Dict[str, DataConfidenceWeights]:
    path = Path(__file__).resolve().parent / "data_confidence_weights.yaml"
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return {
        persona: DataConfidenceWeights(**weights)
        for persona, weights in data.items()
    }


DATA_CONFIDENCE_WEIGHTS_BY_PERSONA: Final[Dict[str, DataConfidenceWeights]] = _load_dc_weights()

# ---------------------------------------------------------------------------
# Source tier classification — explicit and auditable per spec L29
# ---------------------------------------------------------------------------

_SOURCE_TIER_PATTERNS: Final[Dict[str, Literal["tier_1", "tier_2", "tier_3"]]] = {
    "company_10k": "tier_1",
    "company_10q": "tier_1",
    "company_ir": "tier_1",
    "exchange_close": "tier_1",
    "consensus_estimate": "tier_2",
    "sector_peer_data": "tier_2",
    "third_party_aggregator": "tier_3",
    "scraped_tier_3": "tier_3",
    "proxy_imputed": "tier_3",
}

_TIER_SCORES: Final[Dict[str, float]] = {
    "tier_1": 3.0,
    "tier_2": 0.0,
    "tier_3": -2.0,
}

_SOURCE_RELIABILITY_CLAMP_MIN: Final[float] = -8.0
_SOURCE_RELIABILITY_CLAMP_MAX: Final[float] = 12.0

# ---------------------------------------------------------------------------
# Threshold constants — per spec L25-L27, L33, L38-L39, L43-L44
# ---------------------------------------------------------------------------

_FRESHNESS_RECENT_DAYS: Final[float] = 2.0
_FRESHNESS_OK_DAYS: Final[float] = 7.0
_FRESHNESS_STALE_DAYS: Final[float] = 30.0
_FRESHNESS_RECENT_BONUS: Final[float] = 4.0
_FRESHNESS_STALE_PENALTY_MULTIPLIER: Final[float] = -0.5
_FRESHNESS_VERY_STALE_PENALTY: Final[float] = -12.0

_COMPLETENESS_HIGH_THRESHOLD: Final[float] = 0.90
_COMPLETENESS_MID_THRESHOLD: Final[float] = 0.60
_COMPLETENESS_LOW_THRESHOLD: Final[float] = 0.40
_COMPLETENESS_HIGH_BONUS: Final[float] = 6.0
_COMPLETENESS_SPARSE_PENALTY: Final[float] = -8.0
_COMPLETENESS_INSUFFICIENT_PENALTY: Final[float] = -15.0

_CROSS_SOURCE_AGREEMENT_BONUS: Final[float] = 5.0
_CROSS_SOURCE_DISAGREEMENT_PENALTY: Final[float] = -7.0

FILING_RECENCY_BONUS_DAYS: Final[int] = 45
_FILING_RECENCY_BONUS: Final[float] = 4.0

STALE_CAP_VALUE: Final[float] = 40.0

# ---------------------------------------------------------------------------
# DC staleness cap rationale
# ---------------------------------------------------------------------------
# The DC scorer applies a hard cap of value=40.0 when the oldest freshness
# across all content blocks exceeds _DC_STALE_CAP_DAYS. The 30-day value
# reflects quarterly-filing lag in quality-block data (ROIC, FCF conversion,
# quality-of-earnings metrics are derived from quarterly filings and are
# inherently older than price_action or valuation data). A uniform 7-day cap
# would flag every real bundle as stale each quarter regardless of data
# pipeline health, which is not the intended signal.
#
# Per-block cap thresholds (e.g. 7 days for price_action/valuation, 30 days
# for fundamentals/quality) are architecturally cleaner and are deferred as
# a later refactor. Current implementation applies the cap uniformly to the
# oldest freshness across all blocks.
# ---------------------------------------------------------------------------

_DC_STALE_CAP_DAYS: Final[int] = 30
_DC_STALE_CAP_SECONDS: Final[int] = _DC_STALE_CAP_DAYS * 86400

_DATA_BLOCKS: Final[List[str]] = ["fundamentals", "price_action", "valuation", "quality"]

# ---------------------------------------------------------------------------
# Content-block coverage — status degradation signal (independent of rule-fire)
# A block is "meaningfully populated" if it is not None AND at least one of
# its data fields is not None. This drives DEGRADED/UNAVAILABLE status.
# ---------------------------------------------------------------------------

_CONTENT_COVERAGE_DEGRADED_THRESHOLD: Final[int] = 4   # all 4 blocks required for OK
_CONTENT_COVERAGE_UNAVAILABLE_THRESHOLD: Final[int] = 2  # fewer than 2 → UNAVAILABLE


def _count_populated_content_blocks(bundle: FeatureBundle) -> int:
    """Count how many of the 4 content blocks are meaningfully populated.

    A block is meaningfully populated if it is not None AND at least one
    of its data fields has a non-None value.
    """
    count = 0
    for block_name in _DATA_BLOCKS:
        block = getattr(bundle, block_name, None)
        if block is None:
            continue
        # Check if at least one field on the block has a non-None value
        has_data = any(
            getattr(block, attr, None) is not None
            for attr in vars(block)
            if not attr.startswith("_")
        )
        if has_data:
            count += 1
    return count


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def _clamp(val: float, min_val: float, max_val: float) -> float:
    return max(min_val, min(max_val, val))


def _classify_source(source_str: str) -> Literal["tier_1", "tier_2", "tier_3"]:
    """Classify a source string by matching against known tier patterns."""
    for pattern, tier in _SOURCE_TIER_PATTERNS.items():
        if source_str.startswith(pattern) or pattern in source_str:
            return tier
    return "tier_3"  # unknown sources default to lowest tier


def _count_populated_fields(bundle: FeatureBundle) -> tuple[int, int]:
    """Count (populated, total) numeric/data fields across all sub-blocks."""
    total = 0
    populated = 0

    for block_name in _DATA_BLOCKS:
        block = getattr(bundle, block_name, None)
        if block is None:
            # Each block has a known number of fields
            field_counts = {
                "fundamentals": 6,
                "price_action": 5,
                "valuation": 5,
                "quality": 4,
            }
            total += field_counts.get(block_name, 0)
            continue

        for attr_name in vars(block):
            if attr_name.startswith("_"):
                continue
            total += 1
            val = getattr(block, attr_name, None)
            if val is not None:
                populated += 1

    return populated, total


# ---------------------------------------------------------------------------
# Rule functions
# ---------------------------------------------------------------------------

def _rule_freshness(
    bundle: FeatureBundle, weights: DataConfidenceWeights, now: datetime
) -> List[Driver]:
    """Freshness per block. Recent data rewarded, stale data penalized."""
    drivers: List[Driver] = []

    for block_name in _DATA_BLOCKS:
        ts = bundle.freshness.get(block_name)
        if ts is None:
            continue

        age_days = (now - ts).total_seconds() / 86400.0

        if age_days < _FRESHNESS_RECENT_DAYS:
            w = _FRESHNESS_RECENT_BONUS * weights.freshness_weight
            drivers.append(Driver(
                name=f"Recent data on {block_name}",
                weight=w,
                direction="positive"
            ))
        elif age_days <= _FRESHNESS_OK_DAYS:
            # Neutral — no driver emitted but rule still "fired"
            drivers.append(Driver(
                name=f"Acceptable freshness on {block_name}",
                weight=0.0,
                direction="neutral"
            ))
        elif age_days <= _FRESHNESS_STALE_DAYS:
            w = (age_days - _FRESHNESS_OK_DAYS) * _FRESHNESS_STALE_PENALTY_MULTIPLIER * weights.freshness_weight
            drivers.append(Driver(
                name=f"Aging data on {block_name}",
                weight=w,
                direction="negative"
            ))
        else:
            w = _FRESHNESS_VERY_STALE_PENALTY * weights.freshness_weight
            drivers.append(Driver(
                name=f"Data stale on {block_name}",
                weight=w,
                direction="negative"
            ))

    return drivers


def _rule_completeness(
    bundle: FeatureBundle, weights: DataConfidenceWeights
) -> tuple[List[Driver], bool]:
    """Schema coverage. Returns (drivers, should_unavailable)."""
    populated, total = _count_populated_fields(bundle)
    ratio = populated / total if total > 0 else 0.0

    if ratio >= _COMPLETENESS_HIGH_THRESHOLD:
        w = _COMPLETENESS_HIGH_BONUS * weights.completeness_weight
        return [Driver(name="High completeness", weight=w, direction="positive")], False
    elif ratio >= _COMPLETENESS_MID_THRESHOLD:
        return [Driver(name="Adequate completeness", weight=0.0, direction="neutral")], False
    elif ratio >= _COMPLETENESS_LOW_THRESHOLD:
        w = _COMPLETENESS_SPARSE_PENALTY * weights.completeness_weight
        return [Driver(name="Sparse feature bundle", weight=w, direction="negative")], False
    else:
        w = _COMPLETENESS_INSUFFICIENT_PENALTY * weights.completeness_weight
        return [Driver(
            name="Insufficient feature coverage",
            weight=w,
            direction="negative"
        )], True


def _rule_source_reliability(
    bundle: FeatureBundle, weights: DataConfidenceWeights
) -> List[Driver]:
    """Source tier scoring. Tier 1 = +3, Tier 2 = 0, Tier 3 = -2 per source."""
    if not bundle.sources:
        return []

    total = 0.0
    for source_str in bundle.sources.values():
        tier = _classify_source(source_str)
        total += _TIER_SCORES[tier]

    total = _clamp(total, _SOURCE_RELIABILITY_CLAMP_MIN, _SOURCE_RELIABILITY_CLAMP_MAX)
    total *= weights.source_reliability_weight

    if total > 0:
        return [Driver(name="Source reliability strong", weight=total, direction="positive")]
    elif total < 0:
        return [Driver(name="Source reliability weak", weight=total, direction="negative")]
    else:
        return [Driver(name="Source reliability neutral", weight=0.0, direction="neutral")]


def _rule_cross_source(
    bundle: FeatureBundle, weights: DataConfidenceWeights
) -> List[Driver]:
    """Cross-source agreement. In v1, checks presence of multiple sources for blocks."""
    if not bundle.sources:
        return []

    # In v1 with fixture data: if 2+ sources cover distinct blocks and are
    # not all tier_3, treat as agreement. If all sources are tier_3, disagreement.
    source_tiers = [_classify_source(s) for s in bundle.sources.values()]
    tier_3_count = sum(1 for t in source_tiers if t == "tier_3")
    total_sources = len(source_tiers)

    if total_sources >= 2 and tier_3_count == 0:
        w = _CROSS_SOURCE_AGREEMENT_BONUS * weights.cross_source_weight
        return [Driver(name="Cross-source agreement", weight=w, direction="positive")]
    elif total_sources >= 2 and tier_3_count > total_sources / 2:
        w = _CROSS_SOURCE_DISAGREEMENT_PENALTY * weights.cross_source_weight
        return [Driver(name="Source disagreement", weight=w, direction="negative")]
    else:
        return [Driver(name="Cross-source partial", weight=0.0, direction="neutral")]


def _rule_filing_recency(
    bundle: FeatureBundle, weights: DataConfidenceWeights, now: datetime
) -> List[Driver]:
    """Recent filing bonus. If a 10-Q or 10-K source exists within FILING_RECENCY_BONUS_DAYS."""
    if not bundle.sources:
        return []

    filing_patterns = ("company_10q", "company_10k")
    has_recent_filing = False

    for block_name, source_str in bundle.sources.items():
        if any(source_str.startswith(p) for p in filing_patterns):
            ts = bundle.freshness.get(block_name)
            if ts is not None:
                age_days = (now - ts).total_seconds() / 86400.0
                if age_days <= FILING_RECENCY_BONUS_DAYS:
                    has_recent_filing = True
                    break

    if has_recent_filing:
        w = _FILING_RECENCY_BONUS * weights.filing_recency_weight
        return [Driver(name="Recent filing coverage", weight=w, direction="positive")]
    else:
        return [Driver(name="No recent filing", weight=0.0, direction="neutral")]


# ---------------------------------------------------------------------------
# Scorer class
# ---------------------------------------------------------------------------

class DataConfidenceScorer:
    """Data Confidence scorer — the gatekeeper. Pure-function wrapper."""

    def score(
        self,
        bundle: FeatureBundle,
        persona: Persona,
        now: Optional[datetime] = None,
    ) -> ScoreComponent:
        if now is None:
            now = datetime.now(timezone.utc)

        weights = DATA_CONFIDENCE_WEIGHTS_BY_PERSONA.get(
            persona.id, DATA_CONFIDENCE_WEIGHTS_BY_PERSONA["neutral"]
        )

        all_drivers: List[Driver] = []
        touched_freshness: List[datetime] = []

        # Rule 1: Freshness per block
        d_fresh = _rule_freshness(bundle, weights, now)
        if d_fresh:
            all_drivers.extend(d_fresh)
            for block_name in _DATA_BLOCKS:
                ts = bundle.freshness.get(block_name)
                if ts is not None and ts not in touched_freshness:
                    touched_freshness.append(ts)

        # Rule 2: Completeness
        d_complete, unavailable_trigger = _rule_completeness(bundle, weights)
        if d_complete:
            all_drivers.extend(d_complete)

        # Rule 3: Source reliability
        d_source = _rule_source_reliability(bundle, weights)
        if d_source:
            all_drivers.extend(d_source)

        # Rule 4: Cross-source agreement
        d_cross = _rule_cross_source(bundle, weights)
        if d_cross:
            all_drivers.extend(d_cross)

        # Rule 5: Filing recency bonus
        d_filing = _rule_filing_recency(bundle, weights, now)
        if d_filing:
            all_drivers.extend(d_filing)

        # --- UNAVAILABLE short-circuit on extreme sparseness (spec L27, L38) ---
        if unavailable_trigger:
            return ScoreComponent(
                value=0.0,
                drivers=all_drivers[:5],
                confidence=0.0,
                freshness=FreshnessMeta(
                    "data_confidence_scorer", bundle.captured_at, 86400
                ),
                status=ScoreStatus.UNAVAILABLE,
            )

        # --- Degradation logic: content-block coverage drives status ---
        # This is a separate signal from rule-fire counting. DC rules all
        # emit neutral fallbacks, so rule-fire count is always 5/5. The
        # meaningful degradation signal is: how many content blocks exist?
        blocks_populated = _count_populated_content_blocks(bundle)

        confidence = 1.0
        status = ScoreStatus.OK

        if blocks_populated < _CONTENT_COVERAGE_UNAVAILABLE_THRESHOLD:
            return ScoreComponent(
                value=0.0,
                drivers=all_drivers[:5],
                confidence=0.0,
                freshness=FreshnessMeta(
                    "data_confidence_scorer", bundle.captured_at, 86400
                ),
                status=ScoreStatus.UNAVAILABLE,
            )
        elif blocks_populated < _CONTENT_COVERAGE_DEGRADED_THRESHOLD:
            # Some blocks missing → DEGRADED, confidence proportional
            status = ScoreStatus.DEGRADED
            confidence = blocks_populated / len(_DATA_BLOCKS)

        # --- Aggregate ---
        all_drivers.sort(key=lambda d: abs(d.weight), reverse=True)
        top_drivers = all_drivers[:5]

        value = 50.0 + sum(d.weight for d in top_drivers)
        value = _clamp(value, 0.0, 100.0)

        # --- Stale cap (spec L39): if overall bundle age > threshold, cap at 40 ---
        oldest_fresh = min(touched_freshness) if touched_freshness else bundle.captured_at
        bundle_age_seconds = (now - oldest_fresh).total_seconds()
        if bundle_age_seconds > _DC_STALE_CAP_SECONDS:
            value = min(value, STALE_CAP_VALUE)

        return ScoreComponent(
            value=round(value, 2),
            drivers=top_drivers,
            confidence=confidence,
            freshness=FreshnessMeta(
                source="data_confidence_aggregate",
                captured_at=oldest_fresh,
                staleness_threshold_seconds=_DC_STALE_CAP_SECONDS,
            ),
            status=status,
        )


DATA_CONFIDENCE_SCORER = DataConfidenceScorer()


def score_data_confidence(
    bundle: FeatureBundle,
    persona_id: str = "neutral",
    now: Optional[datetime] = None,
) -> ScoreComponent:
    """Module-level helper for generic invocation in tests and the engine."""
    persona = get_persona(persona_id)
    return DATA_CONFIDENCE_SCORER.score(bundle, persona, now=now)
