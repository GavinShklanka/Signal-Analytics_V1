# Signal Analytics — Quantitative Signal Model Specification

**Version:** v1.1.1 (positioning enhancement layer over v1.1 model content)
**Status:** Reference architecture. Not implemented in Slice 1 Streamlit build. Non-governing for current Python code. **Path C (hybrid, augment-not-replace) ratified as current direction as of 2026-04-20.**
**Author:** Gavin Shklanka (Black Point Analytics)
**Date:** 2026-04-20
**Target implementation language:** R (tidymodels / caret ecosystem for walk-forward CV with purging and embargoing)
**Target implementation timeline:** Post Slice 1/2 boundary, pending product-scoping conversation

---

## 0. Positioning of this document within Signal Analytics

This document specifies the **quantitative signal model** — the internal machinery that would produce per-asset, per-bar signal triplets (direction, rank score, confidence) via regime-conditional feature engineering, walk-forward-validated training, and rank-IC-gated evaluation.

It is **distinct from** and **not contradictory to** the other four governing documents at this project's root. The following matrix makes the separation structural rather than prose-only:

| Document | Purpose | Governs current Slice 1 code? | Implementation language | Runtime location |
|---|---|---|---|---|
| `README.md` | Product identity, seven-layer architecture, regulatory posture | Yes | English (policy) | N/A — governance document |
| `PRODUCT_VISION.md` | Seven-layer product expansion, user workflows, Slice plan | Yes | English (specification) | N/A — governance document |
| `MODEL_SPEC.md` | Qualitative LLM layer: structured summaries, RAG, cite-or-fail | No — Layer 5 not yet built | Python (Phase 4.1 onward) | `build/investor_decision_engine/llm_layer/` (future) |
| `HANDOFF_2026-04-20.md` | Session handoff, drift patterns, comprehension protocol | Meta-governance (applies to agent discipline, not runtime code) | English (protocol) | N/A — governance document |
| **`SIGNAL_MODEL_SPEC.md` (this document)** | **Quantitative signal model: feature engineering, regime-conditional weighting, rank-IC evaluation** | **No — reference only, non-governing** | **R (tidymodels / caret), walk-forward + purged-embargoed CV** | **Separate research pipeline, not embedded in Streamlit runtime** |

Two facts the matrix surfaces that matter for all downstream decisions:

1. **This document is the only spec-freeze artifact targeting R, not Python.** The Streamlit app (`build/investor_decision_engine/`) is and remains a Python codebase. The quantitative signal model described here runs as a separate pipeline in R. The two systems communicate via file handoff, not via code imports.
2. **This document is the only spec-freeze artifact that does not govern any current code.** README, PRODUCT_VISION, MODEL_SPEC, and HANDOFF all govern either running code or active agent discipline. SIGNAL_MODEL_SPEC is reference material until a product-scoping ratification activates it.

### 0.1 What changed: predecessor framing vs current framing

The Slice 1 Streamlit build (Prompts 1 through 12 as of this document's date) implements the three-score evaluation engine as a **rules-based deterministic function**. Each scorer (Opportunity, Break Risk, Data Confidence) is a set of named rules with persona-conditioned weights, a proportional-fire degradation contract, and structured driver attribution. The intellectual model underlying the rules-based scorer is heuristic: the developer has codified their investment philosophy as explicit weight multipliers (e.g., Gavin persona weights "Revenue growth acceleration" at 13.5, "Capital efficiency" at 12.05, "Valuation reasonable" at -10.0), and the scorer applies those weights deterministically to whatever features are present in the input `FeatureBundle`.

SIGNAL_MODEL_SPEC.md (this document) is a **different intellectual model**. Instead of codifying investment philosophy as weight multipliers, it proposes a statistical signal engine: features are constructed from market data (eleven families plus five first-class primitives per §5 below), regime state is detected online (Layer 1), and feature weights are themselves a function of regime — learned via walk-forward ridge or logistic regression with purged and embargoed cross-validation, evaluated by rank-IC at 5d / 20d / 60d forward returns across regime states (§7). Output is a signal triplet per asset per bar: direction, rank score, confidence. The rank is statistically calibrated; the confidence is a function of feature coverage and regime certainty.

**The trajectory.** The rules-based scorer encodes *what I think should matter*. The signal model in this document encodes *what statistically has mattered across historical regimes*. These are not the same question, and their outputs can disagree. When they disagree, the disagreement is informative — it may indicate a regime shift the heuristic hasn't priced in, or a spurious statistical artifact the heuristic correctly ignores. Augmenting, not replacing, is the path that preserves this disagreement as a first-class analytical signal (see Path C below).

### 0.2 Decision gate where this document becomes active

At the Slice 1/2 boundary, one of three paths is chosen:

- **Path A** — original Slice 2 scope preserved. This document remains reference material, used to inform the Quantitative Toolkit layer (`PRODUCT_VISION.md` §6) but not structurally integrated. The Toolkit's OLS / Monte Carlo / DuPont modules can draw methodological patterns from here without inheriting the full feature-engineering pipeline.
- **Path B** — Signal Analytics pivots to signal-model-first. This document becomes governing specification for Slice 2. The three-score rule-based scorers are deprecated in favor of a rank-IC-gated signal engine. Slice 2-4 scope rewrites significantly.
- **Path C** — hybrid, augment-not-replace. Three-score architecture remains as the user-facing presentation layer with the rules-based scorers fully intact. The signal model described here runs as a separate R pipeline and contributes its output as an **additional, separately-rendered analytical signal** alongside the Opportunity scorer — not merged into it, not replacing it.

**Current ratified path: Path C (hybrid, augment-not-replace).** Rationale and full architectural specification in §0.3 below.

### 0.3 Path C specification — hybrid integration, augment-not-replace

Path C is the ratified direction as of 2026-04-20. The core commitment:

> The rules-based Opportunity scorer built in Slice 1 Prompt 6 remains fully intact and continues to produce its score, drivers, and persona-conditioned weights exactly as specified. The quantitative signal model described in this document runs as a separate R pipeline and contributes its output as an additional, visibly-distinct analytical signal rendered on the Opportunity page alongside the rules-based score. User sees both. User reasons about both. User learns over time which one produces more useful behavior on which tickers and in which regimes. Agreement between the two is confirmation; disagreement between the two is itself a signal worthy of attention.

#### Why augment, not replace (three reasons specific to this project, not generic)

1. **The rules-based scorer is running now on real infrastructure; the signal model is specification, not code.** Replacing a working deterministic system with an unbuilt statistical one is not an architectural choice, it is a category error. The rules-based scorer will have produced months of output before the signal model produces its first validated rank-IC. Augmenting lets both coexist during that ramp.
2. **The rules-based scorer encodes the developer's investment philosophy as explicit weights.** That philosophy is itself a signal worth preserving against statistical challenge. When the signal model says "long SNOW" and the rules-based scorer says "bad risk-adjusted pick on valuation," the disagreement surfaces a question the developer should think about. Replacement collapses the two into one output and loses the disagreement.
3. **Data-layer readiness is asymmetric.** The rules-based scorer consumes the existing FeatureBundle schema and works on any snapshot. The signal model requires years of point-in-time historical data across the 31-ticker universe, regime labels with zero look-ahead, and walk-forward folds with purging. That data layer is weeks-to-months away at current infrastructure maturity (Alpaca paper-trading account acquired 2026-04-20, no historical snapshots yet ingested). Augmenting does not block the Streamlit build; replacement would.

#### Architectural pattern — two runtimes, one data contract

The quantitative signal model does **not run inside the Streamlit app**. The separation is architecturally load-bearing, not stylistic:

```
┌──────────────────────────────────────────┐        ┌──────────────────────────────────────┐
│  R SIGNAL PIPELINE                       │        │  STREAMLIT APP                       │
│  (tidymodels / caret)                    │        │  (build/investor_decision_engine/)   │
│                                          │        │                                      │
│  - Ingests market data (point-in-time)   │        │  - Reads FeatureBundles (snapshot)   │
│  - Computes features (11 families + 5    │        │  - Runs rules-based scorers          │
│    primitives)                           │        │  - Renders Opportunity / Radar /     │
│  - Detects regimes (Layer 1)             │        │    Basket Lab / Review pages         │
│  - Fits regime-conditional model         │        │  - Produces rules-based Opportunity  │
│    (Layers 2-4)                          │        │    score, Break Risk, Data Confidence│
│  - Emits signal file per snapshot        │        │                                      │
│                                          │        │                                      │
│  CADENCE: offline, triggered manually    │        │  CADENCE: user-driven, on page load  │
│  or on snapshot refresh                  │        │                                      │
│                                          │        │                                      │
└──────────────────────┬───────────────────┘        └──────────────┬───────────────────────┘
                       │                                           │
                       │        FILE HANDOFF (one-way, R → Streamlit)
                       │                                           │
                       └─────────►  signal_output_{snapshot_id}.parquet  ◄─────────┘
                                    (fixed schema, defined below)
```

**Data contract (file schema, tentative v1.1 — ratify at implementation time):**

```
signal_output_{snapshot_id}.parquet
    snapshot_id: str                      # matches FeatureBundle snapshot_id
    ticker: str                           # matches universe.json ticker
    direction: float                      # [-1.0, +1.0], where -1 = short, +1 = long, 0 = neutral
    rank_score: float                     # cross-sectional rank within universe, [0, 1]
    confidence: float                     # [0, 1], a function of feature coverage and regime certainty
    regime_state: str                     # current regime label (e.g., "CALM", "TRANSITION", "PANIC")
    regime_probabilities: dict[str, float]  # soft probabilities across all regime states
    feature_contributions: dict[str, float]  # per-feature attribution to the rank_score
    model_version: str                    # e.g., "v1.1-ridge-2026-Q2"
    computed_at: datetime                 # UTC timestamp when signal was computed
    cv_fold_id: int | None                # if signal was computed during CV, which fold
```

**Integration points on the Streamlit side:**

1. **File reader.** A new module `data/signal_loader.py` reads the signal file for a given `snapshot_id`. Returns a typed dataclass. Handles missing-file case by returning a sentinel value, not by crashing the page.
2. **Opportunity page integration.** The Opportunity page (Prompt 15 as of spec, not yet built) currently renders the rules-based Opportunity score, Break Risk, Data Confidence, drivers, and freshness. It gains a **new, visually-distinct panel** below the score trio titled "Model Signal (R Pipeline)" that renders the signal triplet from the file, alongside regime state and top-3 feature contributions. The rules-based score remains the primary rendering; the model signal is an additional panel.
3. **Agreement indicator.** A small visual chip on the Opportunity page shows whether the rules-based score and the model signal agree on direction (both positive, both negative, or divergent). Divergent cases get a distinct visual treatment to surface the disagreement rather than hide it.
4. **Missing-file behavior.** If `signal_output_{snapshot_id}.parquet` does not exist for the current snapshot, the Streamlit app renders "Model signal not available for this snapshot" instead of the signal panel. The rules-based score continues to render unchanged. The app degrades gracefully; it does not block on the R pipeline's output.
5. **Staleness indicator.** If the signal file exists but its `computed_at` is older than the current snapshot's `captured_at`, the app renders a staleness chip ("Model signal computed from earlier snapshot"). The user sees both the rules-based score (fresh) and the model signal (stale) with clear provenance.

**Cadence assumption:** R pipeline runs on a weekly or per-snapshot-refresh basis, not per-page-load. The file is read once per snapshot and cached in session state for the duration of the session. User-initiated snapshot refresh triggers re-reading.

**Implementation slice assignment:** signal-loader module lands in Slice 2 or Slice 3 depending on the product-scoping conversation outcome. R pipeline implementation itself is a parallel track, not part of any numbered Slice — it has its own repository, its own timeline, and its own evaluation harness (rank-IC, IC stability, calibration tracking per §7 of this document).

#### What this means for the Streamlit build going forward

Nothing in the current Slice 1 code changes. The rules-based Opportunity scorer stays intact. Prompts 13, 14, 15 complete Slice 1 as planned. Path C integration work begins in Slice 2 with the `data/signal_loader.py` module and the Opportunity-page augmentation panel. R pipeline development is a parallel, separately-scheduled track.

Until the R pipeline produces its first validated signal file, the integration scaffolding in the Streamlit app reads from an empty or placeholder signal file and renders "Model signal not yet available" — the architecture is in place, the content arrives when the R work completes.

**Reference-only status reminder.** Until Path C integration code lands in Slice 2 or Slice 3, this document remains reference material. No code in `build/investor_decision_engine/` implements any of its model logic. No remaining Slice 1 prompt (13, 14, 15) consumes it.

### 0.4 Research context

This specification reflects methodology drawn from MBAN 5570 Financial Analytics (Dr. Rahaman), MBAN 5540 Prescriptive Analytics (Dr. Taghavi), and MBAN 5560 ML & AI coursework. Worked examples referenceable at `rpubs.com/Gshklanka` and `github.com/GavinShklanka/mban-toolkit-dashboard`. The walk-forward discipline and purged-embargoed cross-validation pattern trace to López de Prado's *Advances in Financial Machine Learning* and the temporal-split validation applied in the Nova Scotia Vehicle Collision Model work.

---

## 1. Problem statement and hypothesis

**Problem.** Retail-to-institutional investors face a false binary: either trust a static, factor-weighted model that assumes market structure is stationary, or trade discretionarily without systematic signal support. Neither is defensible. Static models fail in regime shifts. Discretionary trading lacks reproducibility.

**Hypothesis.** A rank-ordering signal engine with regime-conditional feature weighting will produce statistically significant rank-IC on held-out data and rank-IC stability across multiple regime states, where a static-weighted equivalent model will not.

**Falsifiability.** If the regime-conditional v1 fails to clear both success criteria on the minimum viable closed loop, the hypothesis is rejected. No face-saving extensions. The finding that regime-conditional weighting does not outperform static weighting is itself a publishable result.

**What this is not.** Not a price predictor. Not a recommendation engine. Not a production trading system. Not a substitute for human judgment at the decision layer.

---

## 2. Technical landscape

Signal Analytics (as described in this document) is organized as a five-layer pipeline: regime detection → signal construction → signal validation → aggregation and modeling → decision translation. The v1 core described here spans Layers 2 through 4, with explicit hooks into Layer 1 (regime state as conditioner) and Layer 5 (discrete action output).

The architectural constraint is that the model must be regime-conditional without being overfit to regime labels. Training uses expanding-window walk-forward data with purged and embargoed cross-validation. Regime labels are themselves online-computable with zero look-ahead. Any feature that cannot be computed in point-in-time form is excluded.

Per asset, per bar, the model outputs a signal triplet: direction, rank score, confidence. Rank-ordering quality is the minimum acceptable output. Calibrated probabilities are tracked from day one but not gating for v1 release.

---

## 3. Design constraints (non-negotiable)

- Online-computable regime labels. No hindsight classification.
- Point-in-time features only. Revised fundamentals and restated macro data are banned unless vintaged.
- Walk-forward with purged and embargoed CV. No random K-fold on time-series data.
- Cross-sectional signals computed on rebased price series, never on cost-basis P&L. Personal P&L does not enter the feature pipeline.
- Rank-ordering is the primary output. Calibration tracked but not gating.

---

## 4. Five-layer architecture

```
Layer 1: Regime Detection           (macro state → soft probabilities)
Layer 2: Signal Construction        (raw features, documented per family)
Layer 3: Signal Validation          (IC, decay, orthogonality, cost)
Layer 4: Aggregation / Modeling     (regime-conditional ranking)
Layer 5: Decision Translation       (rank → discrete action)
```

v1 covers Layers 2–4 with hooks into 1 and 5.

---

## 5. Feature families (eleven core + five first-class primitives)

| # | Family | Scope | Horizon | Half-life |
|---|---|---|---|---|
| 1 | Volatility regime | macro | days–weeks | empirical, regime-stratified |
| 2 | Sector-relative strength | cross-sectional | weeks | months |
| 3 | Commodity stress | macro, conditional | days–months | spot fast, curve slow |
| 4 | Power stress | thematic | weeks–quarters | long |
| 5 | Event risk | per-asset single names | days | sharp post-event |
| 6 | Valuation regime | per-asset | quarters | long |
| 7 | Position role tag | Layer 5 threshold modulator | n/a | n/a |
| 8 | Drawdown / re-entry | per-asset | weeks–months | medium |
| 9 | Sentiment / narrative | thematic-filtered | days | short |
| 10 | Liquidity / microstructure | per-asset | hours–days | very short |
| 11 | Trend context | per-asset, null-hypothesis | weeks–months | high decay |

### First-class primitives beyond the eleven

- Sub-basket dispersion — cross-sectional std dev + per-name z-score within each thematic basket
- Correlation regime state — intra-basket realized correlation regime gate
- Chokepoint state — geopolitical chokepoints as finite-state variables
- FX conditioning — native and home-currency return pair, regime indicator
- Derivatives context — IV, skew, hedge cost, payoff asymmetry

### Family detail

**Family 1 — Volatility regime.** VIX level, 5d delta, 20d percentile, VIX/VIX3M slope, realized vs implied spread. Slope sign flip is the regime-change primitive.

**Family 2 — Sector-relative strength.** XLE/SPY, XLU/SPY, cyber basket vs QQQ, defense basket vs SPY. Per-asset extension: stock vs its sector ETF to isolate idiosyncratic drift. Computed on rebased prices only.

**Family 3 — Commodity stress.** Spot (Brent, WTI, WCS diff, AECO, LNG proxies), curve (front vs 12M slope, realized curve change), differential z-score vs 2-year mean. Conditionally activated when energy-exposed assets are in the cross-section.

**Family 4 — Power stress.** Utility and GRID relative strength; nuclear/power names as ratio to semis. Structural AI-electricity thesis as economic rationale.

**Family 5 — Event risk.** Days to earnings, post-earnings drift pattern, revision dispersion and trend (60d), implied vs historical realized earnings move. Plus event-type classifier output — discrete tags `{EARNINGS, GUIDANCE, M&A, REGULATORY, PRODUCT, LITIGATION, MACRO_SHOCK, GEOPOLITICAL, UNATTRIBUTED}` applied to any bar with `|return| > 2σ` of trailing 60-day vol. Enables regime × event-type interaction features. Unattributed large moves flagged to the failure-mode log for manual review. Single names only.

**Family 6 — Valuation regime.** Forward P/E percentile, EV/EBITDA percentile, P/S percentile for software/cyber, dividend-yield z-score for utilities/midstream, FCF yield z-score as cross-check on multiples.

**Family 7 — Position role tag.** Anchor / core / torque / satellite / probationary. Modulates Layer 5 thresholds only. Probationary bucket disables aggressive ADD. Never enters Layers 1–4.

**Family 8 — Drawdown / re-entry.** 1/3/6-month drawdown depth, recovery slope, buy-zone percentile at entry (where cost basis sits in trailing 52-week range). Plus:

- **Oversold persistence (specified).** Consecutive days with RSI-14 < 30, OR consecutive days with close below 2σ lower Bollinger — whichever is longer. Rolling max over 60 days. Long persistence (>8 days) is a fade signal; short persistence (2–4 days) in rising trend is a dip-buy signal. Regime conditioner selects which interpretation applies.
- **Rebound asymmetry ratio.** Recovery slope (N-day forward return post-trough) divided by drawdown slope (N-day return into trough). Measured only on confirmed troughs (20-day forward > 0). Computed per-asset and per-basket. Expected >1 in transition regimes, ~1 in calm, <1 in panic (failed rebounds). This is the feature that distinguishes dead-cat bounces from regime-change confirmation.

**Family 9 — Sentiment / narrative.** Headline polarity filtered by theme, analyst revision polarity, 25-delta put skew as sentiment proxy.

**Family 10 — Liquidity / microstructure.** ATR expansion, volume vs 20-day, implied vs realized move, put/call ratio, dealer gamma proxy where available.

**Family 11 — Trend context (null-hypothesis features).** Distance from 50-day and 200-day MA (as percent), 50/200 MA cross state (binary), trend slope (linear regression coefficient of 60-day log price). Included primarily as null-hypothesis features. If trend signals dominate in calm regimes and decay in panic, that validates the regime-conditional architecture. If they dominate everywhere, the regime detector isn't doing work. Low weight by default.

### First-class primitives (detail)

**Sub-basket dispersion (cross-sectional, per-basket).** For each thematic basket, compute bar-level cross-sectional standard deviation and per-name z-score vs basket mean. Names with `|z| > 1.5` flagged as `IDIOSYNCRATIC_DIVERGENCE` and routed to a separate attribution path. Gated by correlation regime state (below).

**Correlation regime state (macro + per-basket).** Realized intra-basket correlation (20-day rolling). Percentile within 2-year history. Flag: `DIVERSIFICATION_BROKEN` when >90th percentile. Gates sub-basket dispersion: when correlation regime is broken, dispersion signals are suppressed, because cross-sectional differences are noise when everything moves together. This is the gate that prevents the model from confusing correlated stress for idiosyncratic divergence.

**Chokepoint state (macro-level).** Hormuz, Malacca, Suez, Panama modeled as discrete-state variables `{open, constrained, closed}` with transition probabilities. NOT represented as continuous volatility. Continuous volatility is the consequence of state changes, not a substitute. Chokepoint state conditionally activates commodity stress weighting.

**FX conditioning (measurement + regime conditioning, not prediction).** Every asset carries native-currency return AND home-currency-translated return. FX is a conditioning layer, not a predictive signal family — it changes how returns are measured and enters the model as a regime indicator (oil-correlated CAD regime, risk-on CAD regime, BoC-cycle CAD regime, DXY-cycle dollar regime). For cross-listed assets, brokerage-reported P&L systematically misstates the decision-relevant number during FX regime shifts.

**Derivatives context (per-asset, for options-aware signal expression).** IV rank and IV percentile, 25-delta put skew and term structure, cost of 5%-OTM 30-day protective put as % of notional, payoff asymmetry score when converting a directional signal into an options structure. Enables Layer 5 to evaluate outright equity vs options overlay vs defined-risk spread as three separate implementation paths for the same directional signal.

---

## 6. Modeling approach

**v1 baseline.** Ridge or logistic with regime indicator as both a feature and a stratification variable. Regime indicator enters as soft probability from Layer 1, not a hard label. Penalty tuned on validation folds only.

**v2 candidates.** XGBoost / LightGBM with regime interactions, SHAP-audited. Regime-specific sub-models with soft blending by regime probability. Triple-barrier meta-labeling if output framing shifts from returns to paths.

**Training protocol.**
- Walk-forward, expanding window
- Purged CV (remove overlapping-return windows between train and test)
- Embargoed folds (gap between train and test to prevent autocorrelation leakage)
- Pre-registered retrain cadence (quarterly for v1)
- Isotonic / Platt calibration tracked from day one, not gating

---

## 7. Evaluation hierarchy

Priority-ordered, because this order is where most retail systems quietly cheat themselves:

1. Rank-IC at 5d / 20d / 60d forward returns
2. IC stability across regime states (not just pooled)
3. IC decay curve per feature (empirical half-life)
4. Orthogonality / VIF within economic blocks, not global
5. Net alpha vs blended passive benchmark after transaction costs
6. Regime-conditional Sharpe and max drawdown
7. Calibration (Brier, reliability diagram) — tracked, not gating

---

## 8. Explicit rejections

- Random K-fold on time-series
- SPY as sole benchmark for a thematic portfolio
- Pooled-only evaluation
- Features without point-in-time integrity
- Cost-basis-contaminated cross-sectional signals
- Unaudited ensembles
- Calibration as a v1 release gate

---

## 9. Minimum viable closed loop

- **Universe.** 6 names — one large-cap energy, one small-cap energy, one broad ETF, one single-name tech, one utility, one defense ETF
- **Features.** 6 signals from 3 families (volatility regime, sector-relative strength, valuation regime)
- **Model.** Ridge with soft regime indicator from Layer 1
- **Evaluation.** Walk-forward, purged CV, rank-IC at 20d horizon net of 10 bps round-trip cost
- **Benchmark.** Equal-weight static version of the same universe

**Success criterion (both must hold):**

- Rank-IC statistically significant at 95% CI on held-out data
- Rank-IC stability across at least two regime states observed in the holdout

If the minimum closed loop clears both conditions, Signal Analytics (the quantitative model described here) earns its v2 expansion. If not, the engineering effort redirects to data integrity or labeling framework revision before adding any features.

---

## 10. v2 roadmap items (flagged, not in v1)

**Policy-response signal family.** Central bank decision surprises (FOMC vs OIS-implied, BoC vs consensus), fiscal announcements with dollar magnitude tags, regulatory actions tagged by sector (sanctions, tariffs, executive orders, antitrust), time-since-policy-event as a decay variable. Conditionally activated — only enter the model when a policy event occurred in the trailing 30 days. Otherwise suppressed.

**Rationale for v2 deferral.** Policy-event taxonomy requires curated event database (either third-party vendor dependency or hand-maintained schema). The engineering cost of clean implementation is higher than any other family in the v1 set, and the signal itself has low firing frequency. v1 validates the architecture; v2 adds policy signals once the architecture is proven.

**Other v2 candidates already referenced.**
- XGBoost / LightGBM ensemble layer with SHAP audits
- Regime-specific sub-models with soft blending
- Triple-barrier meta-labeling
- Options execution layer in Layer 5

---

## 11. Revision history

**v1.1.1 (2026-04-20, positioning enhancement)** — No changes to model content (Sections 1-10 unchanged). Section 0 restructured into four subsections (0.1 What changed, 0.2 Decision gate, 0.3 Path C specification, 0.4 Research context). Spec-freeze document bullet list replaced with structural matrix showing purpose, governance, language, and runtime location per document. Path C (hybrid, augment-not-replace) ratified as the current direction with full architectural specification including R-pipeline ↔ Streamlit-app data contract, file schema, integration points, and missing-file graceful-degradation behavior. Critical commitment recorded: rules-based Opportunity scorer from Slice 1 Prompt 6 remains intact; quantitative signal model runs as a separate R pipeline and contributes augmenting signal, never replacing the rules-based output.

**v1.1 (2026-04-20)** — Integration pass. Consolidation of prior deltas C1, C3, C4, C5, C7. C6 (methodological completeness layer) added. C2 (policy-response signals) flagged for v2 roadmap.

- Section 0 (positioning) added. Problem statement + hypothesis + falsifiability.
- Family 5 extended. Event-type classifier with 9-tag taxonomy.
- Family 8 extended. Oversold persistence fully specified. Rebound asymmetry ratio added.
- Family 11 added. Trend context as null-hypothesis features.
- Correlation regime state promoted to first-class primitive. Gates sub-basket dispersion.
- v2 roadmap section added. Policy-response family flagged as scope expansion.

**v1.0** — Original framing. Five-layer architecture, eleven feature families, four first-class primitives. Established in prior session.

---

## 12. Regulatory posture

This specification describes a quantitative research model intended for personal use by its developer on their own registered retirement accounts (TFSA, RRSP) at a Canadian discount brokerage. It is not a registered investment product, not a registered financial service, and does not operate under any securities registration category in any Canadian province or federally.

Signal Analytics, including any implementation derived from this specification, is not registered as an investment advisor, portfolio manager, exempt market dealer, or investment fund manager under any Canadian provincial securities legislation or any National Instrument (including NI 31-103, NI 41-101, NI 81-102, NI 81-105). This specification is used by its developer for personal research purposes at a scale below any threshold triggering registration requirements. It is not a product, not a service offered to any person, and not a substitute for advice from a registered advisor. Anyone other than the developer and the reviewing MBAN 2026 cohort partner should not rely on any output derived from this specification for any investment decision.
