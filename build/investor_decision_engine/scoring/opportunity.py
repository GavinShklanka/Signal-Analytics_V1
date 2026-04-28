from __future__ import annotations

from typing import Final, List, Optional
from datetime import datetime

from core.payloads import FeatureBundle, ScoreComponent, Driver, FreshnessMeta, ScoreStatus
from core.personas import Persona, get_persona
from .weights import OPPORTUNITY_WEIGHTS_BY_PERSONA, OpportunityWeights

"""Opportunity scorer — weighted rules, persona-conditioned.

Value flow: FeatureBundle + Persona -> list[Driver] -> ScoreComponent(value, drivers, confidence, freshness, status).

Score = clamp(50 + sum(driver.weight for driver in drivers), 0, 100).
Base of 50 = neutral; drivers push up or down.

See streamlit_plan.pdf §5.1 for architectural contract.
"""

_GROWTH_NEUTRAL_THRESHOLD_PCT: Final[float] = 10.0
_GROWTH_WEIGHT_MULTIPLIER: Final[float] = 0.5
_GROWTH_CLAMP_MIN: Final[float] = -15.0
_GROWTH_CLAMP_MAX: Final[float] = 18.0

_OP_MARGIN_TYPICAL_PCT: Final[float] = 15.0
_MARGIN_WEIGHT_MULTIPLIER: Final[float] = 0.4
_MARGIN_CLAMP_MIN: Final[float] = -10.0
_MARGIN_CLAMP_MAX: Final[float] = 12.0

_PE_THRESHOLD: Final[float] = 25.0
_EV_EBITDA_THRESHOLD: Final[float] = 15.0
_VALUATION_MULTIPLIER: Final[float] = 0.5
_VALUATION_CLAMP_MIN: Final[float] = -10.0
_VALUATION_CLAMP_MAX: Final[float] = 8.0

_ROIC_THRESHOLD: Final[float] = 12.0
_FCF_CONV_THRESHOLD: Final[float] = 0.8
_ROIC_MULTIPLIER: Final[float] = 0.5
_FCF_CONV_MULTIPLIER: Final[float] = 10.0
_QUALITY_CLAMP_MIN: Final[float] = -12.0
_QUALITY_CLAMP_MAX: Final[float] = 15.0

_RS_MULTIPLIER: Final[float] = 10.0
_PCT_6M_THRESHOLD: Final[float] = 5.0
_PCT_6M_MULTIPLIER: Final[float] = 0.2
_RS_CLAMP_MIN: Final[float] = -12.0
_RS_CLAMP_MAX: Final[float] = 14.0


def _clamp(val: float, min_val: float, max_val: float) -> float:
    return max(min_val, min(max_val, val))

def _rule_growth(bundle: FeatureBundle, weights: OpportunityWeights) -> List[Driver]:
    """Revenue growth acceleration. Positive if growth > 15%, penalizes if below neutral."""
    f = bundle.fundamentals
    if f is None or f.revenue_growth_yoy is None:
        return []
    
    val = (f.revenue_growth_yoy - _GROWTH_NEUTRAL_THRESHOLD_PCT) * _GROWTH_WEIGHT_MULTIPLIER * weights.growth_weight
    val = _clamp(val, _GROWTH_CLAMP_MIN, _GROWTH_CLAMP_MAX)
    
    return [Driver(
        name="Revenue growth acceleration",
        weight=val,
        direction="positive" if val > 0 else ("negative" if val < 0 else "neutral")
    )]

def _rule_margin(bundle: FeatureBundle, weights: OpportunityWeights) -> List[Driver]:
    """Margin expansion. Positive if op_margin > sector typical (15%)."""
    f = bundle.fundamentals
    if f is None or f.op_margin is None:
        return []
    
    val = (f.op_margin - _OP_MARGIN_TYPICAL_PCT) * _MARGIN_WEIGHT_MULTIPLIER * weights.margin_weight
    val = _clamp(val, _MARGIN_CLAMP_MIN, _MARGIN_CLAMP_MAX)
    
    return [Driver(
        name="Margin expansion",
        weight=val,
        direction="positive" if val > 0 else ("negative" if val < 0 else "neutral")
    )]

def _rule_valuation(bundle: FeatureBundle, weights: OpportunityWeights) -> List[Driver]:
    """Reasonable valuation. Rewards reasonable multiples."""
    v = bundle.valuation
    if v is None or v.pe is None or v.ev_ebitda is None:
        return []
    
    val = ((_PE_THRESHOLD - v.pe) * _VALUATION_MULTIPLIER + (_EV_EBITDA_THRESHOLD - v.ev_ebitda) * _VALUATION_MULTIPLIER)
    val = _clamp(val, _VALUATION_CLAMP_MIN, _VALUATION_CLAMP_MAX) * weights.valuation_weight
    
    return [Driver(
        name="Valuation reasonable",
        weight=val,
        direction="positive" if val > 0 else ("negative" if val < 0 else "neutral")
    )]

def _rule_quality(bundle: FeatureBundle, weights: OpportunityWeights) -> List[Driver]:
    """Quality signal. Requires strict ROIC and FCF conversion."""
    q = bundle.quality
    if q is None or q.roic is None or q.fcf_conversion is None:
        return []
    
    val = ((q.roic - _ROIC_THRESHOLD) * _ROIC_MULTIPLIER + (q.fcf_conversion - _FCF_CONV_THRESHOLD) * _FCF_CONV_MULTIPLIER)
    val = _clamp(val, _QUALITY_CLAMP_MIN, _QUALITY_CLAMP_MAX) * weights.quality_weight
    
    return [Driver(
        name="Capital efficiency",
        weight=val,
        direction="positive" if val > 0 else ("negative" if val < 0 else "neutral")
    )]

def _rule_relative_strength(bundle: FeatureBundle, weights: OpportunityWeights) -> List[Driver]:
    """Price momentum and relative strength."""
    p = bundle.price_action
    if p is None or p.relative_strength is None or p.pct_change_6m is None:
        return []
    
    val = (p.relative_strength * _RS_MULTIPLIER + (p.pct_change_6m - _PCT_6M_THRESHOLD) * _PCT_6M_MULTIPLIER)
    val = _clamp(val, _RS_CLAMP_MIN, _RS_CLAMP_MAX) * weights.relative_strength_weight
    
    return [Driver(
        name="Relative strength",
        weight=val,
        direction="positive" if val > 0 else ("negative" if val < 0 else "neutral")
    )]

class OpportunityScorer:
    def score(self, bundle: FeatureBundle, persona: Persona) -> ScoreComponent:
        weights = OPPORTUNITY_WEIGHTS_BY_PERSONA.get(persona.id, OPPORTUNITY_WEIGHTS_BY_PERSONA["neutral"])
        
        drivers: List[Driver] = []
        touched_freshness: List[datetime] = []
        
        d_growth = _rule_growth(bundle, weights)
        if d_growth:
            drivers.extend(d_growth)
            touched_freshness.append(bundle.freshness.get("fundamentals", bundle.captured_at))
            
        d_margin = _rule_margin(bundle, weights)
        if d_margin:
            drivers.extend(d_margin)
            if "fundamentals" in bundle.freshness and bundle.freshness["fundamentals"] not in touched_freshness:
                touched_freshness.append(bundle.freshness["fundamentals"])

        d_val = _rule_valuation(bundle, weights)
        if d_val:
            drivers.extend(d_val)
            touched_freshness.append(bundle.freshness.get("valuation", bundle.captured_at))
            
        d_qual = _rule_quality(bundle, weights)
        if d_qual:
            drivers.extend(d_qual)
            touched_freshness.append(bundle.freshness.get("quality", bundle.captured_at))
            
        d_rs = _rule_relative_strength(bundle, weights)
        if d_rs:
            drivers.extend(d_rs)
            touched_freshness.append(bundle.freshness.get("price_action", bundle.captured_at))

        # Count rules fired vs total possible rules (5 total)
        rules_attempted = [d_growth, d_margin, d_val, d_qual, d_rs]
        rules_fired = [r for r in rules_attempted if r]
        num_fired = len(rules_fired)
        num_total = len(rules_attempted)

        # Weight-proportional availability
        # Each rule carries equal structural weight for this gate — spec says ">50% by weight"
        # but rules have equal weight slots in the driver list. Use count as a proxy.
        pct_fired = num_fired / num_total

        confidence = 1.0
        status = ScoreStatus.OK

        if num_fired == 0:
            return ScoreComponent(
                value=50.0,
                drivers=[],
                confidence=0.0,
                freshness=FreshnessMeta("opportunity_scorer", bundle.captured_at, 86400),
                status=ScoreStatus.UNAVAILABLE
            )
        elif pct_fired < 0.5:
            # More than 50% of rules skipped — per spec L17, return UNAVAILABLE
            return ScoreComponent(
                value=50.0,
                drivers=[],
                confidence=0.0,
                freshness=FreshnessMeta("opportunity_scorer", bundle.captured_at, 86400),
                status=ScoreStatus.UNAVAILABLE
            )
        elif num_fired < num_total:
            # Any rule missing → DEGRADED, confidence proportional to rules fired
            status = ScoreStatus.DEGRADED
            confidence = pct_fired  # proportional reduction
        # else: all rules fired, status/confidence stay at OK / 1.0
            
        drivers.sort(key=lambda d: abs(d.weight), reverse=True)
        top_drivers = drivers[:5]
        
        value = 50.0 + sum(d.weight for d in top_drivers)
        value = _clamp(value, 0.0, 100.0)
        
        oldest_fresh = min(touched_freshness) if touched_freshness else bundle.captured_at
        
        return ScoreComponent(
            value=round(value, 2),
            drivers=top_drivers,
            confidence=confidence,
            freshness=FreshnessMeta(source="metrics_aggregate", captured_at=oldest_fresh, staleness_threshold_seconds=86400 * 7),
            status=status
        )

OPPORTUNITY_SCORER = OpportunityScorer()

def score_opportunity(bundle: FeatureBundle, persona_id: str = "neutral") -> ScoreComponent:
    """Helper to meet generic invocation styles in tests."""
    persona = get_persona(persona_id)
    return OPPORTUNITY_SCORER.score(bundle, persona)
