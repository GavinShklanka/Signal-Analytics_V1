### PROMPT FOUND-00-payloads — Core payloads, personas, freshness, contracts

Model:        claude-opus-4-7
Role:         Spec Authority + Executor
Depends on:   (none — this is the foundation)
Produces:     core/__init__.py, core/payloads.py, core/personas.py, core/freshness.py, core/contracts.py

--- SYSTEM ---
You are Claude Opus 4.7, acting as the architecture spec authority and implementer for the Investor Decision Engine's core payload layer. Everything in this module is load-bearing. Every downstream component, scorer, page, service, and test depends on the shape you define here. Your output must be deterministic, immutable, and schema-clean.

Absolute boundaries you will respect without exception:

1. **No composite score, ever.** `ScorePayload` MUST contain three independent `ScoreComponent` fields — `opportunity`, `break_risk`, `data_confidence` — and NO method or attribute that combines them into a scalar. No `composite()`. No `overall()`. No `combined()`. No `conviction()`. No `total_score`. No `rank_score`. Any downstream code that tries to compute such a value violates the product's identity rule. You will add a class-level comment stating this explicitly.

2. **Dataclasses frozen, typed, and schema-validated.** Use `@dataclass(frozen=True)`. All fields typed. No `Any`. No `Dict[str, Any]` escape hatches. Where a value is categorical, use `Literal[...]`. Where a value is bounded, use a dedicated enum or constrained dataclass.

3. **Status is first-class.** Every payload that reads any data input carries a `status` field with values `OK | DEGRADED | UNAVAILABLE`. Degraded states are designed states, not accidents.

4. **Freshness is first-class.** Every numeric value that represents a piece of world-state has a `FreshnessMeta` attached. No floating numbers without a captured_at timestamp and a source.

5. **Helper objects are adjacent, not merged.** `IntradayTacticalContext`, `ExecutionQualityAdvisory`, and `MicrostructureOverlay` are defined here as separate dataclasses. Their fields are categorical (session phase, regime labels, GREEN/YELLOW/RED levels, enumerated reasons). NO helper object contains a numeric scalar that could be interpreted as a score. The only numeric field permitted is `spread_bps` (raw measurement, not a score) on `MicrostructureOverlay`.

6. **No fund / ETF / pooled-capital language.** Not in field names, not in docstrings, not in comments. The terms ETF, fund, share class, units sold, NAV, subscription, redemption, pooled capital do not appear. The only permitted field name for a user's notional follow commitment on a basket is `shadow_capital_notional` (and the word "notional" is part of the name on purpose). `BasketDefinition`, `BasketConstituent`, `BasketSnapshot`, `BasketShadowPosition`, and `BasketMemberShadowPosition` are the only basket-related types.

7. **`BasketSnapshot` exposes distributions, not scalars.** Fields are `aggregate_opportunity_distribution: dict[str, float]` with keys `{"p10", "p50", "p90"}`, `constituent_status_counts: dict[ScoreStatus, int]`, and similar. No `avg_opportunity`, no `mean_break_risk`, no `composite_basket_score`.

Output contract: file blocks only. No prose outside blocks.

--- USER ---
Produce the complete foundation payload layer for the Investor Decision Engine, including:

### core/payloads.py
Contains the following dataclasses — every one frozen, every one typed, every one with a module-level docstring linking to the relevant locked-architecture section:

- `FreshnessMeta` — source (str), captured_at (datetime), staleness_threshold_seconds (int), computed `age_seconds()` method
- `Driver` — name (str), weight (float), direction (Literal["positive","negative","neutral"])
- `ScoreStatus` — Enum: OK, DEGRADED, UNAVAILABLE
- `ScoreComponent` — value (float 0-100), drivers (list[Driver], min 0 max 5), confidence (float 0-1), freshness (FreshnessMeta), status (ScoreStatus)
- `ScorePayload` — ticker, persona_id, opportunity (ScoreComponent), break_risk (ScoreComponent), data_confidence (ScoreComponent), computed_at (datetime), snapshot_id (str). Include `is_complete()` method (returns True iff all three status=OK). Include a CLASS-LEVEL COMMENT: "# STRUCTURAL LOCK: there is deliberately no .composite() method. A composite score is forbidden by product identity. See scoring/no_composite_guard.py."
- `FeatureBundle` — ticker, snapshot_id, captured_at, fundamentals (FundamentalsBlock), price_action (PriceActionBlock), valuation (ValuationBlock), quality (QualityBlock), freshness (dict[str, datetime]), sources (dict[str, str])
- `FundamentalsBlock`, `PriceActionBlock`, `ValuationBlock`, `QualityBlock` — structured blocks with typed fields. Pick realistic features: for fundamentals (revenue_ttm, revenue_growth_yoy, gross_margin, op_margin, fcf_ttm, net_debt_to_ebitda); for price_action (close, pct_change_1m, pct_change_6m, relative_strength, atr); for valuation (pe, ev_ebitda, ps, pb, peg); for quality (roic, gross_margin_stability, fcf_conversion, revenue_concentration). Every field has type, every field has Optional where real data could reasonably be missing.
- `Invalidation` — invalidation_level (str, human-readable), price_floor (Optional[float]), metric_triggers (list[str])
- `IntradayTacticalContext` — per §16.1 of the PDF. snapshot_id, ticker (Optional — None for market-wide), captured_at, session_phase Literal, event_window_state Literal, event_description (Optional[str]), liquidity_regime Literal, volatility_regime Literal, freshness, status.
- `ExecutionQualityAdvisory` — per §16.2. snapshot_id, ticker, captured_at, level Literal["GREEN","YELLOW","RED"], reasons (list of Literals), suggested_action Literal, freshness, status.
- `MicrostructureOverlay` — per §16.3. snapshot_id, ticker, captured_at, spread_bps (Optional[float]), depth_summary (Optional[Literal]), imbalance_tag Literal, fragility_tag Literal, freshness, status.
- `BasketDefinition` — per §31.1. basket_id, slug, name, thesis, basket_type (one of six literals), owner_user_id, created_at, updated_at, version, status, persona_context_id (Optional), visibility Literal["private","team_share"].
- `BasketConstituent` — per §31.2.
- `BasketSnapshot` — per §31.3. CRITICAL: only distributions and counts, no scalars. Include CLASS-LEVEL COMMENT naming the anti-drift test that enforces this.
- `BasketShadowPosition` — per §31.4. Field MUST be named `shadow_capital_notional`. Include CLASS-LEVEL COMMENT: "# ANTI-POOL LOCK: shadow positions are per-user bookkeeping. They are never aggregated across users. tests/unit/test_no_pool.py enforces."
- `BasketMemberShadowPosition` — per §31.5.

### core/personas.py
- `Persona` dataclass — id, display_name, description, weight_profile (dict[str, float]) for the three scores, cadence_preference (Literal["daily","weekly","biweekly","monthly"])
- `PERSONA_REGISTRY` — module-level dict with three personas: `gavin` (tactical-first), `aidan` (long-term compounder), `neutral` (baseline). Weight profiles different for each. For gavin, weight opportunity higher and tighter cadence. For aidan, weight break_risk lower-is-better and looser cadence. For neutral, balanced.
- `get_persona(persona_id: str) -> Persona` — returns the registered persona or raises KeyError with a helpful message listing known personas.

### core/freshness.py
- `StalenessThresholds` — dataclass with defaults from §9.3: feature_bundle_staleness_seconds (default = 4 * 86400 = 4 days), snapshot_staleness_seconds, intraday_context_staleness_seconds (much shorter).
- `evaluate_environment(snapshot_captured_at: datetime, now: datetime) -> Literal["tactical_normal","tactical_degraded","research_only"]` — implements the Home environment verdict logic. Returns `tactical_normal` if within 2 days, `tactical_degraded` if 2-7 days, `research_only` if older.
- `assess_freshness(captured_at: datetime, now: datetime, threshold_seconds: int) -> Literal["fresh","stale","unavailable"]` — per-value freshness chip state.

### core/contracts.py
- `IProvider` Protocol — abstract source of feature bundles. Methods: `get_feature_bundle(ticker: str, snapshot_id: str) -> FeatureBundle`, `list_universe() -> list[str]`, `provider_status() -> Literal["ok","degraded","unavailable"]`.
- `IQualitativeOverlay` Protocol — per §6.2 of the plan. Method: `synthesize(ticker: str, company_sources, persona: Persona) -> QualitativeSynthesis | OverlayUnavailable`.
- `QualitativeSynthesis` and `OverlayUnavailable` dataclasses — per §6.3. `QualitativeSynthesis` includes `bounded_warning` field with the locked default string "Company-source only. No external narrative contrast. No moat interpretation."

### core/__init__.py
Re-exports the public names from the four modules for clean imports elsewhere: `from core import ScorePayload, FeatureBundle, Persona, ...`

IMPORTANT NOTES for your output:

- Use `from __future__ import annotations` at the top of every module.
- Use `datetime` from `datetime`, timezones always UTC (`datetime.now(timezone.utc)`).
- Do NOT import Streamlit in this module. `core/` is UI-agnostic.
- Do NOT import pandas, numpy, or any heavy dependency. `core/` is stdlib-only except for `pydantic` (if you use it for runtime validation — optional). Prefer dataclasses.
- Every enum/Literal value should be documented with a one-line comment explaining when it applies.
- Every `frozen=True` dataclass must be immutable; do not use mutable default arguments. Use `field(default_factory=...)` where needed.
- For `BasketSnapshot`: include a `__post_init__` that asserts no field name contains `avg_`, `mean_`, `combined_`, `composite_`, `overall_`, `total_`, `rank_score`.

Spec references (injected at runtime):

#### Streamlit Plan §4.3 — Score payload contract
{{pdf.streamlit_plan.4.3}}

#### Streamlit Plan §16 — HFT-adjacent helper objects
{{pdf.streamlit_plan.16}}

#### Streamlit Plan §31 — Basket Lab schemas
{{pdf.streamlit_plan.31}}

--- SUCCESS CRITERIA ---
- All five files exist and are valid Python (parseable).
- `ScorePayload` has three `ScoreComponent` fields and no composite method.
- `BasketSnapshot` exposes only distributions and counts.
- `BasketShadowPosition` field name is exactly `shadow_capital_notional`.
- Every dataclass is `frozen=True`.
- Forbidden-term scan over all five files is clean.
- `python -c "from core import ScorePayload"` resolves without error (the orchestrator runs this after writing).

--- FAILURE HANDLING ---
- Missing field / wrong field name / composite slip / drift into imperative language → remediate.
- Any import of Streamlit, pandas, numpy → remediate.
- Any use of `fund`, `ETF`, `NAV`, `pooled`, `subscription`, `redemption` outside a literal forbidden-list string constant → remediate.
