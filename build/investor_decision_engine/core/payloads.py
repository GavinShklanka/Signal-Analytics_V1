from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Literal, Optional

class ScoreStatus(str, Enum):
    """Enumeration representing the operational status of a score component."""
    OK = "ok"                      # Fully complete and valid.
    DEGRADED = "degraded"          # Available but computed with partial/stale data.
    UNAVAILABLE = "unavailable"    # Cannot be computed.

@dataclass(frozen=True)
class FreshnessMeta:
    """Metadata context required for all world-state numeric measurements."""
    source: str
    captured_at: datetime
    staleness_threshold_seconds: int
    
    def age_seconds(self, now: datetime) -> float:
        return (now - self.captured_at).total_seconds()

@dataclass(frozen=True)
class Driver:
    """A rules-based driver contributing to a score component."""
    name: str
    weight: float
    direction: Literal["positive", "negative", "neutral"]

@dataclass(frozen=True)
class ScoreComponent:
    """Independent component of the overall scoring architecture."""
    value: float  # Scale 0-100
    drivers: list[Driver]  # Min 0, Max 5
    confidence: float  # Scale 0.0-1.0
    freshness: FreshnessMeta
    status: ScoreStatus

@dataclass(frozen=True)
class ScorePayload:
    """
    STRUCTURAL LOCK: there is deliberately no .composite() method. 
    A composite score is forbidden by product identity. 
    See scoring/no_composite_guard.py.
    """
    ticker: str
    persona_id: str
    opportunity: ScoreComponent
    break_risk: ScoreComponent
    data_confidence: ScoreComponent
    computed_at: datetime
    snapshot_id: str
    
    def is_complete(self) -> bool:
        """Returns True if and only if all three components have OK status."""
        return (
            self.opportunity.status == ScoreStatus.OK and 
            self.break_risk.status == ScoreStatus.OK and 
            self.data_confidence.status == ScoreStatus.OK
        )

@dataclass(frozen=True)
class FundamentalsBlock:
    revenue_ttm: Optional[float]
    revenue_growth_yoy: Optional[float]
    gross_margin: Optional[float]
    op_margin: Optional[float]
    fcf_ttm: Optional[float]
    net_debt_to_ebitda: Optional[float]

@dataclass(frozen=True)
class PriceActionBlock:
    close: Optional[float]
    pct_change_1m: Optional[float]
    pct_change_6m: Optional[float]
    relative_strength: Optional[float]
    atr: Optional[float]

@dataclass(frozen=True)
class ValuationBlock:
    pe: Optional[float]
    ev_ebitda: Optional[float]
    ps: Optional[float]
    pb: Optional[float]
    peg: Optional[float]

@dataclass(frozen=True)
class QualityBlock:
    roic: Optional[float]
    gross_margin_stability: Optional[float]
    fcf_conversion: Optional[float]
    revenue_concentration: Optional[float]

@dataclass(frozen=True)
class FeatureBundle:
    """Comprehensive bundle of raw instrument data for the scoring engine."""
    ticker: str
    snapshot_id: str
    captured_at: datetime
    fundamentals: FundamentalsBlock
    price_action: PriceActionBlock
    valuation: ValuationBlock
    quality: QualityBlock
    freshness: dict[str, datetime] = field(default_factory=dict)
    sources: dict[str, str] = field(default_factory=dict)

@dataclass(frozen=True)
class Invalidataion:
    """Expressed boundary conditions for invalidating thesis/scores."""
    invalidation_level: str  # human-readable context
    metric_triggers: list[str] = field(default_factory=list)
    price_floor: Optional[float] = None

@dataclass(frozen=True)
class IntradayTacticalContext:
    """Helper adjacent object; context for executing, not a score."""
    snapshot_id: str
    captured_at: datetime
    session_phase: Literal["pre_market", "open", "midday", "close", "post_market"]
    event_window_state: Literal["quiet", "imminent", "active", "digesting"]
    liquidity_regime: Literal["high", "normal", "thin"]
    volatility_regime: Literal["stable", "elevated", "extreme"]
    freshness: FreshnessMeta
    status: ScoreStatus
    ticker: Optional[str] = None  # None indicates market-wide context
    event_description: Optional[str] = None

@dataclass(frozen=True)
class ExecutionQualityAdvisory:
    """Helper adjacent object; qualitative advisory on execution."""
    snapshot_id: str
    ticker: str
    captured_at: datetime
    level: Literal["GREEN", "YELLOW", "RED"]
    reasons: list[Literal["spread_wide", "depth_thin", "price_moving", "news_event"]]
    suggested_action: Literal["proceed", "wait", "use_limit_strictly", "avoid"]
    freshness: FreshnessMeta
    status: ScoreStatus

@dataclass(frozen=True)
class MicrostructureOverlay:
    """Helper adjacent object; purely raw execution signals."""
    snapshot_id: str
    ticker: str
    captured_at: datetime
    imbalance_tag: Literal["buy_heavy", "sell_heavy", "balanced"]
    fragility_tag: Literal["fragile", "resilient"]
    freshness: FreshnessMeta
    status: ScoreStatus
    spread_bps: Optional[float] = None
    depth_summary: Optional[Literal["thick", "normal", "thin", "hollow"]] = None

@dataclass(frozen=True)
class BasketDefinition:
    """A research definition grouping multiple constituents."""
    basket_id: str
    slug: str
    name: str
    thesis: str
    basket_type: Literal["thematic", "sector", "factor", "custom", "tactical", "watch"]
    owner_user_id: str
    created_at: datetime
    updated_at: datetime
    version: int
    status: Literal["active", "archived", "draft"]
    visibility: Literal["private", "team_share"]
    persona_context_id: Optional[str] = None

@dataclass(frozen=True)
class BasketConstituent:
    """A single ticker registered within a BasketDefinition."""
    ticker: str
    weight_allocation: float
    rationale: str
    added_at: datetime

@dataclass(frozen=True)
class BasketSnapshot:
    """
    ANTI-DRIFT GUARD: This snapshot exposes ONLY distributions and categorical counts.
    It deliberately provides no mean/average scalar fields.
    See: tests/unit/test_basket_no_scalar_score.py
    """
    aggregate_opportunity_distribution: dict[str, float]  # e.g., 'p10', 'p50', 'p90'
    aggregate_break_risk_distribution: dict[str, float]
    aggregate_data_confidence_distribution: dict[str, float]
    constituent_status_counts: dict[ScoreStatus, int]
    
    def __post_init__(self):
        forbidden = r"(avg_|mean_|combined_|composite_|overall_|total_|rank_score|conviction_)"
        for k in self.__dict__.keys():
            assert not re.search(forbidden, k), f"Forbidden prefix/scalar term found in field: {k}"

@dataclass(frozen=True)
class BasketShadowPosition:
    """
    # ANTI-POOL LOCK: shadow positions are per-user bookkeeping. They are never aggregated across users. 
    # tests/unit/test_no_pool.py enforces.
    """
    basket_id: str
    user_id: str
    shadow_capital_notional: float  # MUST be named exactly this
    established_at: datetime

@dataclass(frozen=True)
class BasketMemberShadowPosition:
    """Per-ticker allocations mirroring the parent BasketShadowPosition."""
    basket_id: str
    user_id: str
    ticker: str
    allocated_notional: float
    established_at: datetime
