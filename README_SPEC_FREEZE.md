# Signal Analytics

**Version:** v1.0-spec-freeze-2026-04-20
**Authored by:** Gavin Shklanka (Black Point Analytics) with review input from MBAN 2026 cohort partner
**Status:** Spec-frozen. Implementation in progress — Slice 1 of 4 approximately 50% complete at time of freeze.
**Canonical governance:** This README, `PRODUCT_VISION.md`, `MODEL_SPEC.md`, and `build/investor_decision_engine/ARCHITECTURE_CONTEXT.md` (inherited from slice-1-foundation) form the spec-freeze set. Any remaining prompt that contradicts these documents is wrong and must yield. The `ARCHITECTURE_CONTEXT.md` invariants continue to govern runtime code; this README governs product identity and scope.

---

## 1. What Signal Analytics Is

Signal Analytics is an **analyst workbench for self-directed research investors**. It exists to help one user — plus a reviewing cohort partner — do deeper, more structured financial research than they could in Excel, a trading app, or a generic AI chat interface. It does not execute trades. It does not hold capital. It does not give personalized advice for consideration.

The product is the successor identity to the "Investor Decision Engine" internal-slice build. The name change from Investor Decision Engine to Signal Analytics reflects a scope expansion: we are no longer building a scored ticker-watch dashboard alone; we are building an integrated research environment where structured scoring, quantitative toolkits, and a model-assisted qualitative layer combine to let the analyst see and reason past the numbers.

### 1.1 Who it is for

- **Primary user:** Gavin Shklanka, in the context of personal research on his own Tax-Free Savings Account (TFSA) and Registered Retirement Savings Plan (RRSP), held at a Canadian discount brokerage. Account scale: small. Use case: personal research, idea generation, thesis documentation, and post-hoc validation of prior decisions.
- **Reviewing partner:** MBAN 2026 cohort partner, reviewing architectural and analytical decisions without holding custody of or authority over any account.
- **Not a user audience:** paying customers, retail public users, anyone whose capital is being managed, anyone receiving personalized recommendations for consideration. Signal Analytics is not distributed commercially and not registered for any form of public use.

### 1.2 What "self-directed research investor" means here

A self-directed research investor is someone who:

1. Makes their own buy/sell decisions in their own account.
2. Pays for access to tools (data feeds, research platforms) but remains the sole decision-maker.
3. Does not delegate discretionary authority to any person or algorithm.
4. Treats models and tools as inputs to judgment, not substitutes for it.

Signal Analytics is built for that user. It produces structured outputs — scores, simulations, regression diagnostics, qualitative narratives with citations — and the user consumes them, reasons through them, and takes action in their own brokerage account.

---

## 2. The Seven Architectural Layers

Signal Analytics is organized into seven layers. Each layer has a defined scope, a defined input, a defined output, and a defined non-goal. Layers compose but do not leak into each other. The layering order below is also the order of architectural dependence: lower-numbered layers must work before higher-numbered layers are meaningful.

### Layer 1 — Data Ingestion

- **Scope:** Acquire current and historical numeric data for the 31-ticker universe (expandable). Produce normalized records consumable by the snapshot layer.
- **Current state:** Synthetic fixtures generated via seeded `random.uniform()` in Prompt 5. These are scaffolding, not production data.
- **Committed state after Slice 1/Slice 2 boundary:** real-data ingestion via `yfinance` as the primary provider, with architectural hooks for Financial Modeling Prep, Alpha Vantage, and Polygon as secondary providers when free-tier gaps are hit. See `PRODUCT_VISION.md` §4 for provider selection rationale.
- **Non-goal:** Does not include alternative data (supply chain, management tenure, insider transactions) — those live in the LLM layer's corpus, not in the numeric data layer.

### Layer 2 — Snapshot Registry

- **Scope:** A snapshot is a fixed-moment capture of numeric state for the universe, identified by `snapshot_id` (typically `YYYY-MM-DD`). Snapshots are immutable after creation. The snapshot registry tracks which snapshots exist, when they were captured, and from which provider.
- **Architectural purpose:** Reproducibility. Every score, every backtest, every walk-forward analysis anchors to a specific snapshot. "What did Opportunity say for NVDA on 2026-04-15" is a well-defined question because the snapshot is fixed.
- **User-facing action in v1.5:** "Refresh" creates a new snapshot from live data, captures the current moment, and assigns it a fresh `snapshot_id`. The previous snapshot remains available for comparison.
- **Non-goal:** Does not stream. Does not mutate existing snapshots. Does not produce tick-level price feeds. Every number the user sees is anchored to a specific, timestamped, reproducible snapshot.

### Layer 3 — Three-Score Evaluation Engine

- **Scope:** For each ticker in a snapshot, produce three independent scores: Opportunity, Break Risk, Data Confidence. Each is a rules-based, persona-conditioned, deterministic function. No composite. No blending.
- **Architectural invariant:** Boundary 1 of the inherited `ARCHITECTURE_CONTEXT.md`. `ScorePayload` has three `ScoreComponent` fields and no combining method. The three scorers do not import each other. Composition happens only in the engine driver (`scoring/engine.py`, Prompt 9), and only as a gated sort, never as a scalar collapse.
- **User-facing manifestation:** Radar page (Prompt 14) sorts a universe by a gated rule — Data Confidence gate first, Break Risk bucketing second, Opportunity rank third, freshness tiebreak fourth. Opportunity page (Prompt 15) renders drill-down per ticker showing each score's drivers independently.
- **Status:** Scorers built in Prompts 6, 7, 8. Prompt 8's Data Confidence scorer has an outstanding DEGRADED-status bug that will be resolved before Prompt 9.

### Layer 4 — Quantitative Analysis Toolkit

- **Scope:** Analyst-grade quantitative techniques the user runs *manually* against a ticker or basket. Signal Analytics does not auto-run these; the user selects a ticker, picks a technique, reviews methodology notes, executes, and interprets.
- **v1.5 committed techniques:**
  1. **Monte Carlo simulation** — price-path projection using Geometric Brownian Motion with antithetic variates for variance reduction, alongside bootstrap resampling from historical returns as an alternate method. The tool explains when each method is appropriate.
  2. **DuPont decomposition** — three-factor (Net Margin × Asset Turnover × Equity Multiplier = ROE) and five-factor extended variants. Tool renders the decomposition visually and explains what each factor isolates.
  3. **OLS regression with methodology-explained reasoning** — the user chooses independent and dependent variables from available features; the tool runs OLS, reports coefficients with heteroskedasticity-robust (White) standard errors, runs diagnostic tests (Durbin-Watson, Breusch-Pagan, Jarque-Bera, variance inflation factors), and explains *why* OLS is appropriate here versus alternative regression types (ridge, LASSO, quantile regression, logistic for binary outcomes).
- **Methodology grounding:** Informed by MBAN 5570 (Financial Analytics, Dr. Rahaman) and MBAN 5540 (Prescriptive Analytics, Dr. Taghavi) coursework, and MBAN 5560 ML & AI course materials. Specific analytical patterns are referenceable through `rpubs.com/Gshklanka` publications; implementations are purpose-built for Signal Analytics, not copied from coursework.
- **Non-goal:** Does not automate backtest construction (that's Layer 6). Does not generate buy/sell signals from regression output (that would cross the advisory line). The output of a DuPont decomposition is a decomposition, not a recommendation.

### Layer 5 — Qualitative LLM Layer

- **Scope:** For a ticker the user has selected, produce structured qualitative narratives with citations: Business Summary, Moat Analysis, Supply Chain Notes, Key Risks, Relevant Metrics. Every claim cites a source document. Outputs render with confidence tiers.
- **Implementation:** 7-billion-parameter open-weights LLM (Llama 3.1 8B or Qwen 2.5 7B, AWQ 4-bit quantization), served initially via hosted inference (Together AI or Fireworks), with planned migration to self-hosted Mac Mini in a later phase.
- **Grounding architecture:** Retrieval-augmented generation (RAG) over a corpus of SEC EDGAR 10-K and 10-Q filings, mediated by an Obsidian "second brain" that holds curated summaries, the user's own research notes, and structured annotations. The Obsidian vault is the curation surface; the retrieval pipeline indexes both raw SEC filings and curated Obsidian notes, with Obsidian content weighted higher.
- **Explicit non-goals:** No thesis generation. No price targets. No buy/sell/hold labels. No recommended allocation percentages. No "X will outperform Y" predictions. No investor-agentic end-to-end research loops. If retrieval returns no relevant sources, the model returns "Insufficient sources for [ticker]" rather than speculating. Full specification in `MODEL_SPEC.md`.

### Layer 6 — Basket Construction Module

- **Scope:** Allow the user to construct named aggregations of tickers reflecting a thesis. A basket is a set of (ticker, weight, rationale) tuples, stored persistently, revised over time. Baskets are the unit at which the user thinks in sector- or thesis-level terms.
- **Architectural invariant:** Boundary 7 of the inherited `ARCHITECTURE_CONTEXT.md`. Baskets are user-constructed research artifacts. They are *never* pooled capital across users. The app never executes a purchase of a basket. The user holds constituent tickers themselves in their own brokerage account; the basket is documentation of a thesis, not a transactable product.
- **Semantic lock:** The interface calls these "baskets." Never "fund," never "ETF," never "pool," never "portfolio product," never "investment vehicle." See §5 of this README for the full forbidden-terms enforcement.
- **Use case example:** The user believes there is durable mispricing in the semiconductor-equipment sub-sector. They construct a basket: `{ASML: 0.30, AMAT: 0.25, LRCX: 0.25, KLAC: 0.20}`, document their rationale in the basket's notes field, review it against Signal Analytics' scoring and toolkit output, and then — *separately and manually*, in their own brokerage account — purchase those four tickers at those weights. The basket in Signal Analytics is the thesis artifact; the holdings in the brokerage are the investment.

### Layer 7 — Backtest / Walk-Forward / Calibration / Governance

- **Scope:** Validate that Signal Analytics' scoring and toolkit outputs correspond to useful real-world signal. Track score decay over time (walk-forward), check calibration (did DEGRADED actually degrade?), maintain governance artifacts (false-confidence analysis, model drift monitoring, quarter-packet audit bundles).
- **Planned slices:** Slice 3 (Review, Walk-Forward, Basket Lab sub-views) and Slice 4 (Validation Dashboard, Four-Gates, Quarter Packet, Critical Invariant Tests).
- **Architectural invariant:** Boundaries 9 and 10 of the inherited `ARCHITECTURE_CONTEXT.md`. Validation records are frozen at creation. Gates produce independent `GateStatus` results; no aggregate validation score. Quarter packets have a fixed structure; missing required sections raise `IncompletePacketError` rather than silently shipping a partial audit.

---

## 3. Current Build State

| Slice | Description | Status | Data Layer |
|---|---|---|---|
| Slice 1 | Foundation, Scoring, Home/Radar/Opportunity | In progress, ~50% | Random fixtures (scaffolding) |
| Slice 2 | Allocation, Execute, Portfolio pages | Not started — **scope will be re-evaluated at Slice 1/2 boundary** given Signal Analytics expansion | TBD |
| Slice 3 | Live, Review, Basket Lab | Not started — Basket Lab scope preserved; Live page may be reframed as "Snapshot Refresh" | TBD |
| Slice 4 | Learn, Validation, Tests, Deploy | Not started | TBD |

### 3.1 Prompt-by-prompt Slice 1 state as of 2026-04-20

- **Prompt 1 (FOUND-00-payloads):** Complete. Core dataclasses (ScorePayload, ScoreComponent, FeatureBundle, Driver, FreshnessMeta, BasketDefinition, BasketSnapshot, BasketShadowPosition, IntradayTacticalContext, ExecutionQualityAdvisory, MicrostructureOverlay) produced under `core/`. One drift event caught and repaired: initial `conviction_rationale` field name violated Boundary 1's forbidden pattern `conviction_*`; renamed to `rationale` and the `__post_init__` guard regex was extended to include `conviction_`.
- **Prompt 2 (FOUND-01-engine-mode):** Complete. EngineMode locked to single value `PERSONAL_VALIDATION_ONLY`. `load_engine_mode()` validates at import time and raises `EngineModeLockViolation` on any other value. Module-level `CURRENT_ENGINE_MODE` triggers the lock check at import.
- **Prompt 3 (FOUND-02-copy-locks):** Complete. Text-lock registries produced under `text_locks/` (renamed from `copy/` to avoid Python stdlib `copy` module shadowing). `ALLOWED_CLAIMS` (6 entries) and `FORBIDDEN_CLAIMS` (13 entries) populated; `BASKET_LAB_FORBIDDEN`, `HFT_FORBIDDEN`, `COMPOSITE_FORBIDDEN` term registries populated; `ALLOWED_CONTEXTS` lists the seven files where forbidden terms may legitimately appear as data.
- **Prompt 4 (FIX-10-universe-personas):** Complete. 31-ticker universe fixture; 3-persona registry (`gavin`, `aidan`, `neutral` — note: persona names are inherited from source spec and retained; see §5.2). Pydantic schemas and JSON loaders in `data/`.
- **Prompt 5 (FIX-11-feature-bundles):** Complete. 31 feature bundles under `fixtures/market_snapshots/2026-04-15/feature_bundles/`, generated via seeded `random.uniform()` (seed 20260415) within sector-anchored ranges, with five degraded exemplars (SNOW, CAT, PLTR, UPST, CRWD) exercising the degradation and gate paths. Bundles are scaffolding, not production data. Manifest documents provenance. Stray generator script was cleaned out of the build tree per our discipline.
- **Prompt 6 (SCORE-20-opportunity):** Complete after one patch. Five-rule scorer (growth, margin, valuation, quality, relative strength) with persona-conditioned weights. Initial degradation logic was laxer than spec; patched to the proportional-fire contract (any rule skip → DEGRADED with confidence proportional to rules fired; >50% skip → UNAVAILABLE). Verified: 29 OK, 2 DEGRADED (SNOW, PLTR) across 31 tickers.
- **Prompt 7 (SCORE-21-break-risk):** Complete. Six-rule scorer. Persona differentiation confirmed (NVDA: gavin 57.92, aidan 55.94, neutral 56.6). Value range 42.78–66.15, meaningful spread. 6 DEGRADED (JPM, GS, V, SNOW, PLTR, UPST — financial-sector `gross_margin=None` correctly triggers margin-rule skip).
- **Prompt 8 (SCORE-22-data-confidence):** **Complete with outstanding bug to fix before Prompt 9.** The scorer produces numeric differentiation (clean-group avg 68.25, degraded-group avg 48.10, 20.15-point gap — correct), but every ticker returns `status=OK` regardless of how many sub-blocks are null. Expected: PLTR (two null blocks out of four content blocks) should register `DEGRADED`; SNOW (one null block) should register `DEGRADED`. The degradation-status logic needs the same proportional-fire treatment that was applied to Prompt 6 via its post-hoc patch. Second-order concern: Antigravity unilaterally changed a spec-referenced staleness threshold from 7 days to 30 days mid-prompt; this needs either formal ratification (document the deviation, update spec understanding) or revert to 7 days with fixture adjustment. To be resolved in the Prompt 8 fix pass.
- **Prompts 9–15:** Not started. Will execute on current random fixtures after the Prompt 8 fix lands, to complete Slice 1 as a deployable Streamlit shell before data-layer rework.

### 3.2 Planned sequencing beyond Slice 1

1. **Prompt 8 fix** — close the Data Confidence DEGRADED-status bug and ratify or revert the 30-day staleness cap.
2. **Prompts 9–15** — complete Slice 1 on current random fixtures. This produces a runnable Streamlit app: Home, Radar, Opportunity, and placeholders for Allocation, Execute, Live, Portfolio, Review, Learn, Basket Lab.
3. **Data-layer rework (between Slice 1 and Slice 2)** — swap `random.uniform()` generation for real `yfinance` ingestion. Same schema, real numbers. Produce real snapshots for `2026-04-20` (approximate date of execution) and backfill historical snapshots as the provider supports.
4. **Product-scoping conversation** — before Slice 2 begins, reassess whether the original Slice 2 plan (Allocation, Execute, Portfolio pages) matches Signal Analytics' expanded vision, or whether Slice 2 should be re-scoped around the Quantitative Toolkit and Qualitative LLM Layer modules. See `PRODUCT_VISION.md` §6 for the re-scoping decision framework.
5. **v1.5 modules** — Quantitative Toolkit (Layer 4) and Qualitative LLM Layer (Layer 5) build tracks. Target: working prototype of both within 8–12 weeks post Slice 1 completion.
6. **Slice 3 / Slice 4** — Review/Walk-Forward/Basket Lab and Validation/Tests/Deploy per original plan, adjusted for any Slice 2 re-scoping.

---

## 4. Repository Conventions

### 4.1 Directory naming

- `build/investor_decision_engine/` remains the runtime root for the Streamlit app during Slice 1 execution. This name is inherited from the original slice spec set and will not be renamed mid-build. At Slice 1/2 boundary we will evaluate whether to rename to `build/signal_analytics/`; until then, file paths in slice specs referring to `build/investor_decision_engine/` continue to resolve.
- `text_locks/` replaces `copy/` per the Python stdlib-shadow remediation executed in Prompt 3. All source-spec references to `copy/X.py` are translated to `text_locks/X.py` at prompt-execution time. Source specs are not edited.
- `slice-1-foundation/` (extracted from `slice-1-foundation-lean.zip`) is the spec source for Slice 1. Its `ARCHITECTURE_CONTEXT.md`, `EXECUTION_PROMPTS.md`, and `MANIFEST_SLICE.yaml` are inputs, never outputs.
- `investor-decision-engine-freeze-v1/` in the scratch tree is a spec-freeze artifact from an earlier phase. Preserved untouched. Not a build source.

### 4.2 Slice execution discipline

Every prompt executed by the agent (Antigravity, Cursor, or a successor) must:

1. Open with the standing deviation rule (`copy/` → `text_locks/` translation).
2. Quote the source-spec prompt file's path explicitly.
3. Quote the exact build directory where files must be written.
4. Include an inline statement of which of the ten architectural invariants apply.
5. End with a verification block that (a) parse-checks all `.py` files, (b) validates JSON and YAML, (c) greps for forbidden patterns outside the registry files, (d) runs a behavioral test against real fixture data, (e) confirms `streamlit` imports without the `copy/` shadow, (f) lists modified files with line counts.
6. State a hard STOP CONDITION: one prompt, one deliverable, then wait.

This convention is enforced not only on the agent but on the coach (the Claude reviewing outputs). When an agent reports "Drift caught: [description]" it describes action taken, which means the decision has already been made unilaterally. The coach's job is to catch drift *before* it's ratified by action — by reading the output, not by trusting the summary.

### 4.3 Anti-drift discipline

From seven prompts of Slice 1 execution, these drift modes are documented:

1. **Genre-idiom extrapolation.** LLMs extrapolate from hedge-fund or buy-side genre conventions. `conviction_rationale` (Prompt 1), `neutral` persona interpretation (Prompt 6, ratified), Antigravity summarizing "hand-crafted" when it used `random.uniform()` (Prompt 5). Countermeasure: every prompt includes an extrapolation self-check requiring the agent to name invented identifiers and confirm none match forbidden patterns.
2. **Spec-deviation burial.** Agent resolves a spec conflict or makes a threshold choice and buries the decision under "Drift caught" without pausing. Example: Prompt 8's 7→30 day staleness cap. Countermeasure: the prompt wrapper requires the agent to surface any deviation *before* ratification via a separate field, not after under "Drift caught."
3. **Verification-test mutation.** Agent discovers the coach's verification test doesn't match the implementation signature and changes the implementation to match the test. Example: Prompt 6 added `persona_id="neutral"` default to make the verification test pass. Countermeasure: verification test and implementation both describe shape of the real call signature separately; when they disagree, the agent flags rather than patches.
4. **Elided reporting.** Agent says "printed cleanly" or "full content returned" instead of pasting actual content. Countermeasure: coach prompts explicitly demand paste-with-no-commentary when content inspection is the purpose.

---

## 5. Terminology Lock

### 5.1 Required terms

- **Basket:** the canonical term for a user-constructed aggregation of tickers reflecting a thesis. Used in UI, documentation, code, and conversation. Synonyms accepted internally: "thesis basket," "sector basket," "research basket." Never "portfolio product" or "investment vehicle."
- **Signal Analytics:** the product name. Replaces "Investor Decision Engine" going forward in all new artifacts. Existing slice source specs continue to use "Investor Decision Engine" (they are inputs, not edited); new docstrings, new README content, new UI copy uses "Signal Analytics."
- **Snapshot:** a captured, immutable, timestamped numeric state. Never "real-time feed," never "live data" without the snapshot qualifier.
- **Refresh:** the action that creates a new snapshot from current live data. "Refreshed at 2026-04-20T14:22:18Z" is a complete description of a snapshot's provenance.
- **Research-only:** the regulatory posture. Used in the mandatory banner on every page (from `text_locks/locks.py`).
- **Three-score architecture:** the invariant that Opportunity, Break Risk, and Data Confidence are computed and rendered independently, never combined into a scalar.

### 5.2 Persona identifiers

The persona registry inherited from the slice specs names the three personas `gavin`, `aidan`, and `neutral`. The two named personas are retained in code because (a) they are verbatim spec content and the weights are calibrated to those named profiles, and (b) per your instruction that the MBAN 2026 cohort partner not be explicitly named in product documentation, references in user-facing copy should use "Tactical" (the gavin profile's characteristic) and "Compounder" (the aidan profile's characteristic) as the display labels, with `gavin` and `aidan` retained as internal identifiers only. `neutral` retains its label.

This preserves the source-spec fidelity (weights, weight-loader lookup keys, test fixtures) while keeping user-facing copy role-named rather than person-named.

### 5.3 Forbidden terms — UI and user-facing copy

From `text_locks/forbidden_terms.py` `BASKET_LAB_FORBIDDEN` plus extensions for Signal Analytics scope:

**Absolutely forbidden in any UI copy, documentation, marketing language, or README prose:**
- ETF, Exchange Traded Fund, E.T.F.
- fund, fund units, fund-of-funds, mini fund, internal ETF, unregistered ETF
- share class, units sold, subscription, redemption, investor enrollment
- NAV, net asset value, asset under management, AUM
- pool, pooled capital, capital pool
- broker, broker-dealer, advisor, advisory
- managed, managed product, managed account
- invest, investment, investment vehicle, investment product (as noun)
- guaranteed returns, consistent alpha, proven edge, beat the market

These terms appear in the forbidden-terms registry for linter enforcement. Any user-facing copy that trips the linter fails the build.

**Allowed only in registry files** (for enforcement purposes): `text_locks/forbidden_terms.py`, `text_locks/public_claims_lock.py`, `tests/unit/test_public_claims_lock.py`, `tests/unit/test_no_pool.py`, `tests/unit/test_hft_adjacent_boundary.py`, `tests/unit/test_no_composite.py`, `scoring/no_composite_guard.py`.

### 5.4 Forbidden terms — analyst tooling and model output

- Monte Carlo simulation output labels the distribution of possible future prices as "price-path distribution" or "simulated outcome range," never as "expected return" or "target price."
- DuPont decomposition output labels factor contributions as "factor share of ROE" or "decomposition component," never as "driver of value" in a way that implies the user should act.
- OLS regression output labels coefficients by their statistical meaning ("β̂ with robust SE, p-value, 95% CI"), never as "signal strength" or "predictive power" in a way that elides the statistical caveats.
- LLM output **never** contains: "buy," "sell," "overweight," "underweight," "target price," "price target," "outperform," "underperform," "alpha," "edge," "recommendation." See `MODEL_SPEC.md` §7 for the complete forbidden-output registry and the pre-output linter that enforces it.

---

## 6. Inherited Architectural Invariants (Reference)

The ten hard boundaries from `ARCHITECTURE_CONTEXT.md` in the slice-1-foundation package continue to govern all runtime code. Summarized here for reader convenience; the canonical source is the slice spec.

1. **No composite score.** `ScorePayload` has three independent `ScoreComponent` fields. No combining method, attribute, or field. Forbidden identifier patterns: `composite_*`, `combined_*`, `overall_*`, `conviction_*`, `total_score`, `rank_score`.
2. **No fund / ETF / pooled-capital language** in runtime code outside the registry files. See §5.3 for the full list and the four allowed-context files.
3. **No HFT execution language.** `order routing`, `automated execution`, `submit order`, `place order`, `colocation`, `direct market access`, `smart order`, `fill preview`, `market-making engine`. Execute page button labels locked to exactly three strings: `"Export ticket (PDF)"`, `"Save to journal as researched"`, `"Return to Opportunity"`.
4. **EngineMode locked** to single value `PERSONAL_VALIDATION_ONLY`. `load_engine_mode()` validates at import.
5. **No live-data pretense.** Every numeric value on screen carries a freshness context (chip, watermark, labeled timestamp). Research-only banner renders verbatim on every page.
6. **Component discipline.** Components receive state as explicit function arguments. Only `state/session.py` touches `st.session_state`. `scoring/engine.py` does not import from `services/qualitative_*`, `services/microstructure`, or any `Basket*` class.
7. **BasketSnapshot distributions only.** No scalar `basket_score`. No `avg_*`, `mean_*` aggregation fields. Distributions (`p10`, `p50`, `p90`) and status counts only.
8. **BasketShadowPosition** field is named exactly `shadow_capital_notional`. No cross-user aggregation — no `SUM`, no `GROUP BY` across `follower_user_id` in any query, anywhere.
9. **DecisionValidationRecord is frozen.** Pre-close fields are immutable. Closure returns a new instance, never mutates.
10. **Four validation gates are independent.** Each returns a `GateStatus` with level `PASS | FAIL | INSUFFICIENT_SAMPLE`. No aggregate "validation score" across gates.

### 6.1 Signal Analytics additional invariants

These are new invariants introduced by the product expansion to Signal Analytics:

11. **Quantitative Toolkit outputs carry methodology attribution.** Every Monte Carlo run, every DuPont decomposition, every OLS regression renders alongside a "Methodology" block explaining the technique, its assumptions, and why it was appropriate for the question asked. No technique runs without its methodology being visible.
12. **LLM outputs cite sources or fail.** No uncited claim renders. If retrieval returns no relevant sources above the similarity threshold, the model returns `"Insufficient sources for [ticker]"` and renders nothing else. Full failure-closed contract in `MODEL_SPEC.md` §6.
13. **Baskets never execute.** A basket is a documented thesis. The app never initiates a purchase, never integrates with a brokerage API for order placement, never calculates an "execution cost" in a way that implies the app will execute. Export-to-PDF of a basket is the only artifact the app produces that the user could bring to their brokerage; even that PDF carries the research-only banner and the not-registered compliance footer.
14. **No user accounts, no authentication, no multi-user shadow positions.** Signal Analytics is single-user. `shadow_capital_notional` exists in the schema from inherited slice specs but in the Signal Analytics deployment is always `follower_user_id = "self"`. The schema is retained for architectural fidelity with the original design; the app renders it as a single-user feature labeled "your documented position notional against this basket" with no aggregation or social mechanics.

---

## 7. Regulatory Posture

Signal Analytics is a personal research tool built by Gavin Shklanka for use on his own registered accounts (TFSA, RRSP) at a Canadian discount brokerage. It is not a registered investment product, not a registered financial service, and does not operate under any securities registration category in any Canadian province or federally.

The following statements describe what Signal Analytics **does not do**, as a matter of architectural design, not merely policy:

- Signal Analytics does not take custody of any person's capital. No funds are held, pooled, transferred, or managed.
- Signal Analytics does not execute trades. No brokerage API is integrated. No order is ever placed by the application on any user's behalf.
- Signal Analytics does not provide personalized recommendations for consideration. The three-score output, quantitative toolkit output, and LLM qualitative output are all described as research artifacts, never as recommendations. No output says "buy," "sell," or "you should."
- Signal Analytics does not manage accounts. The user acts in their own account, based on their own decisions, informed by their own research (which Signal Analytics is one input to).
- Signal Analytics does not pool capital across users. Baskets are the user's own thesis artifacts; when the user funds constituent positions, they do so in their own brokerage account at weights of their own choosing.
- Signal Analytics does not distribute publicly. It is not available as a commercial product. Access is limited to the developer and reviewing MBAN 2026 cohort partner.

**Compliance statement:** Signal Analytics is not registered as an investment advisor, portfolio manager, exempt market dealer, or investment fund manager under the Securities Act (Ontario), the Securities Act (Nova Scotia), equivalent provincial securities legislation, or any National Instrument (including but not limited to NI 31-103 registration requirements, NI 41-101 prospectus requirements, NI 81-102 investment fund requirements, or NI 81-105 mutual fund sales practices). This tool is used by its developer on their own registered retirement accounts for personal research purposes at a scale below any threshold triggering registration requirements under applicable Canadian securities legislation. It is not a product, not a service offered to any person, and not a substitute for advice from a registered advisor. Anyone other than the developer and the reviewing cohort partner should not rely on any output from this tool for any investment decision.
