from __future__ import annotations

"""Break Risk scorer — fragility rules, persona-conditioned.

POLARITY CONVENTION: Higher score = higher risk = thesis more fragile.
This is the OPPOSITE of Opportunity (where higher = better).
Data Confidence follows Opportunity's convention (higher = better).

Value flow: FeatureBundle + Persona -> list[Driver] -> ScoreComponent(value, drivers, confidence, freshness, status).

Score = clamp(50 + sum(driver.weight for driver in drivers), 0, 100).
Base of 50 = neutral; positive-weight drivers INCREASE break risk,
negative-weight drivers DECREASE break risk.

See streamlit_plan.pdf §5.1 for architectural contract.
"""

import yaml
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Final, List, Dict

from core.payloads import FeatureBundle, ScoreComponent, Driver, FreshnessMeta, ScoreStatus
from core.personas import Persona, get_persona

# ---------------------------------------------------------------------------
# Weight profile — loaded from YAML config
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class BreakRiskWeights:
    valuation_fragility_weight: float
    margin_fragility_weight: float
    concentration_fragility_weight: float
    leverage_fragility_weight: float
    technical_fragility_weight: float


def _load_break_risk_weights() -> Dict[str, BreakRiskWeights]:
    path = Path(__file__).resolve().parent / "break_risk_weights.yaml"
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return {
        persona: BreakRiskWeights(**weights)
        for persona, weights in data.items()
    }


BREAK_RISK_WEIGHTS_BY_PERSONA: Final[Dict[str, BreakRiskWeights]] = _load_break_risk_weights()

# ---------------------------------------------------------------------------
# Threshold constants — every magic number has a name
# ---------------------------------------------------------------------------

_PE_FRAGILITY_THRESHOLD: Final[float] = 30.0
_EV_EBITDA_FRAGILITY_THRESHOLD: Final[float] = 20.0
_VALUATION_STRETCH_MULTIPLIER: Final[float] = 0.5
_VALUATION_CLAMP_MIN: Final[float] = 0.0
_VALUATION_CLAMP_MAX: Final[float] = 15.0

_MARGIN_COMPRESSION_RATIO: Final[float] = 0.4
_MARGIN_COMPRESSION_BASE_WEIGHT: Final[float] = 8.0
_MARGIN_COMPRESSION_CLAMP_MIN: Final[float] = 0.0
_MARGIN_COMPRESSION_CLAMP_MAX: Final[float] = 12.0

_CONCENTRATION_THRESHOLD: Final[float] = 0.4
_CONCENTRATION_MULTIPLIER: Final[float] = 20.0
_CONCENTRATION_CLAMP_MIN: Final[float] = 0.0
_CONCENTRATION_CLAMP_MAX: Final[float] = 10.0

_LEVERAGE_THRESHOLD: Final[float] = 3.0
_LEVERAGE_MULTIPLIER: Final[float] = 3.0
_LEVERAGE_CLAMP_MIN: Final[float] = 0.0
_LEVERAGE_CLAMP_MAX: Final[float] = 12.0

_TECHNICAL_BREAK_1M_THRESHOLD: Final[float] = -10.0
_TECHNICAL_SUPPORT_CLEAN_THRESHOLD: Final[float] = 10.0
_TECHNICAL_BREAK_CLAMP_MIN: Final[float] = 0.0
_TECHNICAL_BREAK_CLAMP_MAX: Final[float] = 8.0
_TECHNICAL_CLEAN_CLAMP_MIN: Final[float] = -6.0
_TECHNICAL_CLEAN_CLAMP_MAX: Final[float] = 0.0

_BS_STRENGTH_LEVERAGE_CAP: Final[float] = 1.0
_BS_STRENGTH_FCF_FLOOR: Final[float] = 1.0
_BS_STRENGTH_BONUS: Final[float] = -5.0
_BS_STRENGTH_CLAMP_MIN: Final[float] = -5.0
_BS_STRENGTH_CLAMP_MAX: Final[float] = 0.0


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def _clamp(val: float, min_val: float, max_val: float) -> float:
    return max(min_val, min(max_val, val))


# ---------------------------------------------------------------------------
# Rule functions — each returns list[Driver] (0 or 1 element)
# ---------------------------------------------------------------------------

def _rule_valuation_extension(bundle: FeatureBundle, weights: BreakRiskWeights) -> List[Driver]:
    """Valuation stretched vs sector. PE > 30 or EV/EBITDA > 20 increases fragility."""
    v = bundle.valuation
    if v is None or (v.pe is None and v.ev_ebitda is None):
        return []

    pe_excess = max(0.0, (v.pe or 0.0) - _PE_FRAGILITY_THRESHOLD)
    ev_excess = max(0.0, (v.ev_ebitda or 0.0) - _EV_EBITDA_FRAGILITY_THRESHOLD)
    raw = (pe_excess + ev_excess) * _VALUATION_STRETCH_MULTIPLIER
    val = _clamp(raw, _VALUATION_CLAMP_MIN, _VALUATION_CLAMP_MAX) * weights.valuation_fragility_weight

    return [Driver(
        name="Valuation stretched vs sector",
        weight=val,
        direction="positive" if val > 0 else "neutral"
    )]


def _rule_margin_compression(bundle: FeatureBundle, weights: BreakRiskWeights) -> List[Driver]:
    """Margin compression signal. Operating leverage concern if op_margin < gross_margin * 0.4."""
    f = bundle.fundamentals
    if f is None or f.op_margin is None or f.gross_margin is None:
        return []

    threshold = f.gross_margin * _MARGIN_COMPRESSION_RATIO
    if f.op_margin < threshold:
        gap = threshold - f.op_margin
        raw = min(gap * 0.8, _MARGIN_COMPRESSION_BASE_WEIGHT)
        val = _clamp(raw, _MARGIN_COMPRESSION_CLAMP_MIN, _MARGIN_COMPRESSION_CLAMP_MAX) * weights.margin_fragility_weight
    else:
        val = 0.0

    if val == 0.0:
        return [Driver(name="Margin compression risk", weight=0.0, direction="neutral")]

    return [Driver(
        name="Margin compression risk",
        weight=val,
        direction="positive"
    )]


def _rule_concentration(bundle: FeatureBundle, weights: BreakRiskWeights) -> List[Driver]:
    """Revenue concentration risk. > 40% revenue from top segment increases fragility."""
    q = bundle.quality
    if q is None or q.revenue_concentration is None:
        return []

    if q.revenue_concentration > _CONCENTRATION_THRESHOLD:
        excess = q.revenue_concentration - _CONCENTRATION_THRESHOLD
        raw = excess * _CONCENTRATION_MULTIPLIER
        val = _clamp(raw, _CONCENTRATION_CLAMP_MIN, _CONCENTRATION_CLAMP_MAX) * weights.concentration_fragility_weight
    else:
        val = 0.0

    return [Driver(
        name="Revenue concentration risk",
        weight=val,
        direction="positive" if val > 0 else "neutral"
    )]


def _rule_leverage(bundle: FeatureBundle, weights: BreakRiskWeights) -> List[Driver]:
    """Balance sheet strain. Net debt/EBITDA > 3.0 increases fragility."""
    f = bundle.fundamentals
    if f is None or f.net_debt_to_ebitda is None:
        return []

    if f.net_debt_to_ebitda > _LEVERAGE_THRESHOLD:
        excess = f.net_debt_to_ebitda - _LEVERAGE_THRESHOLD
        raw = excess * _LEVERAGE_MULTIPLIER
        val = _clamp(raw, _LEVERAGE_CLAMP_MIN, _LEVERAGE_CLAMP_MAX) * weights.leverage_fragility_weight
    else:
        val = 0.0

    return [Driver(
        name="Balance sheet leverage",
        weight=val,
        direction="positive" if val > 0 else "neutral"
    )]


def _rule_technical_break(bundle: FeatureBundle, weights: BreakRiskWeights) -> List[Driver]:
    """Technical break level. Near break if 1m change < -10%. Clean if well above support."""
    p = bundle.price_action
    if p is None or (p.pct_change_1m is None and p.pct_change_6m is None):
        return []

    pct_1m = p.pct_change_1m if p.pct_change_1m is not None else 0.0

    if pct_1m < _TECHNICAL_BREAK_1M_THRESHOLD:
        raw = abs(pct_1m - _TECHNICAL_BREAK_1M_THRESHOLD) * 0.5
        val = _clamp(raw, _TECHNICAL_BREAK_CLAMP_MIN, _TECHNICAL_BREAK_CLAMP_MAX) * weights.technical_fragility_weight
        return [Driver(
            name="Near technical break",
            weight=val,
            direction="positive"
        )]
    elif pct_1m > _TECHNICAL_SUPPORT_CLEAN_THRESHOLD:
        raw = -(pct_1m - _TECHNICAL_SUPPORT_CLEAN_THRESHOLD) * 0.3
        val = _clamp(raw, _TECHNICAL_CLEAN_CLAMP_MIN, _TECHNICAL_CLEAN_CLAMP_MAX) * weights.technical_fragility_weight
        return [Driver(
            name="Technical support clean",
            weight=val,
            direction="negative"
        )]
    else:
        return [Driver(
            name="Technical level neutral",
            weight=0.0,
            direction="neutral"
        )]


def _rule_balance_sheet_strength(bundle: FeatureBundle, weights: BreakRiskWeights) -> List[Driver]:
    """Balance sheet strength bonus. Low leverage + high FCF conversion reduces fragility."""
    f = bundle.fundamentals
    q = bundle.quality
    if f is None or q is None or f.net_debt_to_ebitda is None or q.fcf_conversion is None:
        return []

    if f.net_debt_to_ebitda < _BS_STRENGTH_LEVERAGE_CAP and q.fcf_conversion > _BS_STRENGTH_FCF_FLOOR:
        val = _clamp(_BS_STRENGTH_BONUS, _BS_STRENGTH_CLAMP_MIN, _BS_STRENGTH_CLAMP_MAX)
        return [Driver(
            name="Balance sheet clean",
            weight=val,
            direction="negative"
        )]

    return [Driver(
        name="Balance sheet clean",
        weight=0.0,
        direction="neutral"
    )]


# ---------------------------------------------------------------------------
# Scorer class
# ---------------------------------------------------------------------------

class BreakRiskScorer:
    """Break Risk scorer — pure-function wrapper, persona-conditioned."""

    def score(self, bundle: FeatureBundle, persona: Persona) -> ScoreComponent:
        weights = BREAK_RISK_WEIGHTS_BY_PERSONA.get(
            persona.id, BREAK_RISK_WEIGHTS_BY_PERSONA["neutral"]
        )

        drivers: List[Driver] = []
        touched_freshness: List[datetime] = []

        d_val = _rule_valuation_extension(bundle, weights)
        if d_val:
            drivers.extend(d_val)
            touched_freshness.append(bundle.freshness.get("valuation", bundle.captured_at))

        d_margin = _rule_margin_compression(bundle, weights)
        if d_margin:
            drivers.extend(d_margin)
            touched_freshness.append(bundle.freshness.get("fundamentals", bundle.captured_at))

        d_conc = _rule_concentration(bundle, weights)
        if d_conc:
            drivers.extend(d_conc)
            touched_freshness.append(bundle.freshness.get("quality", bundle.captured_at))

        d_lev = _rule_leverage(bundle, weights)
        if d_lev:
            drivers.extend(d_lev)
            if "fundamentals" in bundle.freshness and bundle.freshness["fundamentals"] not in touched_freshness:
                touched_freshness.append(bundle.freshness["fundamentals"])

        d_tech = _rule_technical_break(bundle, weights)
        if d_tech:
            drivers.extend(d_tech)
            touched_freshness.append(bundle.freshness.get("price_action", bundle.captured_at))

        d_bs = _rule_balance_sheet_strength(bundle, weights)
        if d_bs:
            drivers.extend(d_bs)
            # Touches fundamentals + quality — both may already be tracked
            for key in ("fundamentals", "quality"):
                ts = bundle.freshness.get(key, bundle.captured_at)
                if ts not in touched_freshness:
                    touched_freshness.append(ts)

        # --- Degradation logic (same contract as patched Opportunity scorer) ---
        rules_attempted = [d_val, d_margin, d_conc, d_lev, d_tech, d_bs]
        rules_fired = [r for r in rules_attempted if r]
        num_fired = len(rules_fired)
        num_total = len(rules_attempted)
        pct_fired = num_fired / num_total

        confidence = 1.0
        status = ScoreStatus.OK

        if num_fired == 0:
            return ScoreComponent(
                value=50.0,
                drivers=[],
                confidence=0.0,
                freshness=FreshnessMeta("break_risk_scorer", bundle.captured_at, 86400),
                status=ScoreStatus.UNAVAILABLE
            )
        elif pct_fired < 0.5:
            return ScoreComponent(
                value=50.0,
                drivers=[],
                confidence=0.0,
                freshness=FreshnessMeta("break_risk_scorer", bundle.captured_at, 86400),
                status=ScoreStatus.UNAVAILABLE
            )
        elif num_fired < num_total:
            status = ScoreStatus.DEGRADED
            confidence = pct_fired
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
            freshness=FreshnessMeta(
                source="fragility_aggregate",
                captured_at=oldest_fresh,
                staleness_threshold_seconds=86400 * 7
            ),
            status=status
        )


BREAK_RISK_SCORER = BreakRiskScorer()


def score_break_risk(bundle: FeatureBundle, persona_id: str = "neutral") -> ScoreComponent:
    """Module-level helper for generic invocation in tests and the engine."""
    persona = get_persona(persona_id)
    return BREAK_RISK_SCORER.score(bundle, persona)
