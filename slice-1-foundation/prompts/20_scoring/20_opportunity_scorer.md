### PROMPT SCORE-20-opportunity — Opportunity scorer (weighted rules, persona-conditioned)

Model:        claude-opus-4-7
Role:         Executor
Depends on:   FOUND-00-payloads, FIX-11-feature-bundles
Produces:     scoring/__init__.py, scoring/opportunity.py, scoring/weights.py

--- SYSTEM ---
You are implementing the Opportunity scorer as a transparent, rules-based, persona-conditioned engine. Real rules. Real computation. No ML, no magic numbers without rationale. Every driver contribution must be attributable — the Opportunity page will render the top-3 drivers per score and a human will read them.

Absolute boundaries:

1. **Rules, not models.** No scikit-learn, no trained model, no regression fit at runtime. The weighted rules and thresholds are explicit in `weights.py` and are auditable.
2. **Persona-conditioned weights, not persona-conditioned facts.** Same `FeatureBundle` scored under Gavin vs Aidan yields different scores because weights differ, not because facts change. This is the architectural contract from §5.4 of the plan.
3. **Driver attribution is mandatory.** Every rule that contributes to the final value emits a `Driver` with name, weight, and direction. Score = clamp(50 + sum(drivers), 0, 100) or equivalent documented formula.
4. **No composite leakage.** The scorer returns a `ScoreComponent`. It does not read `break_risk` or `data_confidence` values from anywhere. Scores are independent.
5. **Graceful degradation.** If features required for a rule are missing, that rule is skipped and `ScoreComponent.status = DEGRADED` with the confidence reduced proportionally. If too many rules skip (>50% by weight), `status = UNAVAILABLE` and no value is returned.

--- USER ---
Produce the Opportunity scorer.

### scoring/weights.py

Persona-conditioned weight tables. A `WeightProfile` dataclass (frozen) holds, per persona, the multiplier to apply to each rule category. Example shape:

```python
@dataclass(frozen=True)
class OpportunityWeights:
    growth_weight: float             # revenue growth acceleration
    margin_weight: float             # margin expansion
    valuation_weight: float          # reasonable valuation
    quality_weight: float            # ROIC, FCF conversion
    relative_strength_weight: float  # price momentum
```

`OPPORTUNITY_WEIGHTS_BY_PERSONA: Final[dict[str, OpportunityWeights]]` with three entries:

- `gavin` (tactical-first): growth=1.2, margin=1.0, valuation=0.7, quality=0.6, relative_strength=1.3
- `aidan` (long-term compounder): growth=1.0, margin=1.1, valuation=1.1, quality=1.4, relative_strength=0.5
- `neutral`: all 1.0

Similar but opposite-signed weight profiles for the break_risk scorer (defined in 21_break_risk_scorer.md) and the data_confidence scorer (22) — but those are separate prompts. Only emit opportunity weights here.

### scoring/opportunity.py

Module structure:

```python
"""Opportunity scorer — weighted rules, persona-conditioned.

Value flow: FeatureBundle + Persona -> list[Driver] -> ScoreComponent(value, drivers, confidence, freshness, status).

Score = clamp(50 + sum(driver.weight for driver in drivers), 0, 100).
Base of 50 = neutral; drivers push up or down.

See streamlit_plan.pdf §5.1 for architectural contract.
"""
```

Implement `class OpportunityScorer`:
- Constructor takes no args (pure function wrapper with hooks for dependency injection in tests).
- Method `score(bundle: FeatureBundle, persona: Persona) -> ScoreComponent`.

Rules to implement (every rule is a module-level function `_rule_<name>(bundle, weights) -> list[Driver]`):

1. **Revenue growth acceleration**
   - Inputs: `bundle.fundamentals.revenue_growth_yoy`.
   - Positive contribution if growth > 15%, strong positive if > 30%.
   - Driver: name="Revenue growth acceleration", weight = (growth - 10) * 0.5 * weights.growth_weight, clamped to [-15, +18].

2. **Margin expansion**
   - Inputs: `bundle.fundamentals.gross_margin`, `bundle.fundamentals.op_margin`.
   - Positive if op_margin > sector-typical (proxy: 15% absolute), penalize if declining.
   - Driver: name="Margin expansion", weight = (op_margin - 15) * 0.4 * weights.margin_weight, clamped to [-10, +12].

3. **Reasonable valuation**
   - Inputs: `bundle.valuation.pe`, `bundle.valuation.ev_ebitda`.
   - Positive if pe < 25 and ev_ebitda < 15.
   - Driver: name="Valuation reasonable", weight = negative contribution if multiples stretched, positive if below thresholds. Clamped to [-10, +8]. Multiply by weights.valuation_weight.

4. **Quality signal (ROIC + FCF conversion)**
   - Inputs: `bundle.quality.roic`, `bundle.quality.fcf_conversion`.
   - Positive if roic > 12% and fcf_conversion > 0.8.
   - Driver: name="Capital efficiency", weight = f(roic, fcf_conversion) * weights.quality_weight.

5. **Relative strength**
   - Inputs: `bundle.price_action.relative_strength`, `bundle.price_action.pct_change_6m`.
   - Positive if RS > 0 and 6m change > 5%.
   - Driver: name="Relative strength", weight clamped to [-12, +14], multiplied by weights.relative_strength_weight.

Aggregation:
- Run all five rules. Each returns a `Driver` list (usually one driver, sometimes zero if input missing).
- Collect all drivers.
- If fewer than 3 rules contributed (missing inputs), reduce `confidence` to 0.5; if fewer than 2, `status = DEGRADED` and confidence = 0.3; if 0, `status = UNAVAILABLE` and return early.
- Sort drivers by absolute weight, keep top 5 for return (the ScoreComponent only holds 5 max).
- Compute final value: `value = max(0.0, min(100.0, 50.0 + sum(d.weight for d in drivers)))`.
- Compute freshness: worst-of the `bundle.freshness` values touched by the rules that fired.

Public API:
- Module-level singleton `OPPORTUNITY_SCORER = OpportunityScorer()` for use by the engine.

### scoring/__init__.py

Re-exports `OpportunityScorer`, `OPPORTUNITY_SCORER`. Will accumulate exports as subsequent prompts land.

IMPORTANT IMPLEMENTATION NOTES:

- Use `from __future__ import annotations`.
- Every rule function has a docstring explaining the rationale and the threshold choices.
- Every threshold is a module-level `Final[float]` constant with a descriptive name (e.g. `_GROWTH_NEUTRAL_THRESHOLD_PCT: Final[float] = 10.0`), not a magic number inline.
- Pure functions — no side effects, no global mutation, no imports from `services/`, `state/`, or `streamlit`.
- Unit-testable: the scorer can be instantiated, a handcrafted `FeatureBundle` fed in, and the output inspected.

Spec reference:

#### Streamlit Plan §5 — Deterministic scoring integration plan
{{pdf.streamlit_plan.5}}

--- SUCCESS CRITERIA ---
- `scoring/opportunity.py` has 5 rule functions, clear threshold constants, driver attribution, and status logic.
- `OPPORTUNITY_WEIGHTS_BY_PERSONA` contains three profiles with differentiating weights.
- No imports from Streamlit, services, state.
- `OpportunityScorer().score(sample_bundle, gavin_persona)` returns a valid `ScoreComponent` with populated drivers.
- `test_scoring_opportunity.py` (written in slice 4) passes once implemented.

--- FAILURE HANDLING ---
- Magic numbers inline without named constants → remediate.
- Missing driver attribution → remediate.
- Any dependency on break_risk or data_confidence inputs → remediate.
- Any ML library import → remediate.
