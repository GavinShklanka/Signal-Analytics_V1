### PROMPT SCORE-21-break-risk — Break Risk scorer (fragility rules)

Model:        claude-opus-4-7
Role:         Executor
Depends on:   SCORE-20-opportunity
Produces:     scoring/break_risk.py

--- SYSTEM ---
You are implementing the Break Risk scorer — the fragility gauge. High Break Risk = thesis fragile = capital posture conservative. It reads the same `FeatureBundle` as the Opportunity scorer, but through a different rule lens.

Absolute boundaries:

1. **Independence.** Break Risk never reads Opportunity's output. They score the same facts through different interpretive lenses.
2. **Fragility, not prediction.** Rules surface *what could break the thesis*, not probabilities of loss. E.g. "valuation stretched vs sector" is a fragility signal; "stock will drop 10%" is forbidden framing.
3. **Higher score = higher risk.** Opposite direction from Opportunity. Document this in the module header. The convention across the three scores: Opportunity and Data Confidence — higher is better; Break Risk — higher is worse.
4. **Drivers carry negative or positive weights depending on whether they reduce or increase fragility**, but the final score is always in [0, 100] with 50 as neutral.

--- USER ---
Produce the Break Risk scorer.

### scoring/break_risk.py

Module-level rules (each a `_rule_<n>(bundle, weights) -> list[Driver]` function):

1. **Valuation extension** — if pe > 30 or ev_ebitda > 20, driver "Valuation stretched vs sector" with positive weight (increases break risk). Clamp to [0, +15]. Multiply by `weights.valuation_fragility_weight`.

2. **Margin compression signal** — if op_margin trending down (proxy: compare to a sector-typical rolling baseline, or simply if op_margin < gross_margin * 0.4 which indicates operating leverage concerns). Driver "Margin compression risk" with positive weight. Multiply by `weights.margin_fragility_weight`.

3. **Concentration risk** — if `bundle.quality.revenue_concentration` > 0.4 (40% of revenue from top customer or segment), driver "Revenue concentration risk". Positive weight clamped to [0, +10].

4. **Balance sheet strain** — if `bundle.fundamentals.net_debt_to_ebitda` > 3.0, driver "Balance sheet leverage". Positive weight scaled by excess above threshold, clamped to [0, +12].

5. **Technical break level** — if `bundle.price_action.close` is within 5% of a 200-day low or if 1m change < -10%, driver "Near technical break". Positive weight clamped to [0, +8]. If price is well above support, driver "Technical support clean" with NEGATIVE weight (reduces break risk) clamped to [-6, 0].

6. **Balance sheet strength bonus** — if net_debt_to_ebitda < 1.0 and fcf_conversion > 1.0, driver "Balance sheet clean" with negative weight [-5, 0].

Aggregation is identical to the Opportunity scorer in structure:
- Base value 50.
- `value = clamp(50 + sum(driver weights), 0, 100)`.
- Drivers sorted by absolute weight, top 5 kept.
- Status/confidence degrades based on missing inputs.

Module-level weight table:

```python
@dataclass(frozen=True)
class BreakRiskWeights:
    valuation_fragility_weight: float
    margin_fragility_weight: float
    concentration_fragility_weight: float
    leverage_fragility_weight: float
    technical_fragility_weight: float

BREAK_RISK_WEIGHTS_BY_PERSONA: Final[dict[str, BreakRiskWeights]] = {
    "gavin":   BreakRiskWeights(1.2, 1.0, 0.8, 0.9, 1.4),   # tactical-first cares more about technicals
    "aidan":   BreakRiskWeights(0.9, 1.3, 1.2, 1.4, 0.6),   # long-term compounder cares more about balance sheet and concentration
    "neutral": BreakRiskWeights(1.0, 1.0, 1.0, 1.0, 1.0),
}
```

Public API:
- `class BreakRiskScorer` with `score(bundle, persona) -> ScoreComponent`.
- Module-level singleton `BREAK_RISK_SCORER = BreakRiskScorer()`.

Spec reference:

#### Streamlit Plan §5 — Deterministic scoring integration plan
{{pdf.streamlit_plan.5}}

--- SUCCESS CRITERIA ---
- 6 rule functions, each producing at most one `Driver`.
- `BREAK_RISK_WEIGHTS_BY_PERSONA` differs meaningfully across personas.
- Module header documents: "Higher score = higher risk" convention.
- No imports from `scoring.opportunity` or `scoring.data_confidence`.
- Pure functions, stdlib-only.

--- FAILURE HANDLING ---
- Reads from Opportunity's output → remediate.
- Uses predictive language ("will drop", "next week") → remediate.
- Missing the balance-sheet-strength negative-weight driver (per the plan example) → remediate.
