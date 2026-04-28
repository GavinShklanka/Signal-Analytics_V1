# Signal Analytics — Product Vision

**Version:** v1.0-spec-freeze-2026-04-20
**Relationship to other spec documents:** Companion to `README.md`. Expands each architectural layer from the README into full specification. Referenced by all remaining build prompts for scope clarification. Authoritative over contradicting language in slice source specs (which are inherited Investor Decision Engine artifacts).

---

## 0. Scope of this document

The `README.md` establishes Signal Analytics' identity, architectural layers, and regulatory posture. This document expands the seven architectural layers with full scope definitions, specific deliverable lists, data-provider commitments, methodology grounding, non-goals, and phasing decisions. It is the document a future implementer (human or agent) reads to understand *what exactly we are building*, broken down far enough to write prompts against.

---

## 1. Vision statement

Signal Analytics exists because a self-directed research investor with quantitative training and analytical curiosity needs tools that match their sophistication. Generic brokerage dashboards are too shallow. Bloomberg terminals are too expensive and bundle advisory apparatus the user does not need. AI chat interfaces hallucinate financial claims and produce confidently wrong narratives. Pre-packaged robo-advisors remove the user's agency entirely.

The gap is a tool that:

- Produces **structured, reproducible, persona-conditioned evaluation** of individual tickers (the three-score engine).
- Provides **analyst-grade quantitative techniques** with transparent methodology, so the user runs Monte Carlo, DuPont, OLS, and understands not just what the output says but why the technique was appropriate.
- Offers a **disciplined qualitative layer** — an LLM that reads 10-Ks, maps supply chains, names competitive moats, and flags business-model risks, always with citations and always refusing to speculate when sources are absent.
- Lets the user **construct thesis-level aggregations (baskets)** that represent their sector views or structural bets, held and executed entirely in their own brokerage account.
- Maintains a **backtest and calibration layer** that keeps the user honest about whether their signals have actually worked.

Signal Analytics is built by one analyst for one analyst's use, reviewed by one cohort partner. Its ambition is not to scale to a product that other people pay for. Its ambition is to be the best possible personal research workbench for one rigorous user, deep rather than broad, opinionated rather than generic.

---

## 2. The primary user workflow

A typical Signal Analytics session looks like this:

1. User opens the app. Home page renders, showing the latest snapshot's timestamp ("Current snapshot: 2026-04-20T14:22:18Z") and a summary of what changed since the previous snapshot.
2. User clicks Refresh. Current live data ingests into a new snapshot with `snapshot_id = 2026-04-20`. Previous snapshot remains available.
3. Radar page shows the 31-ticker universe sorted by the gated rule: Data Confidence gate first (tickers failing the DC gate are demoted), then Break Risk bucket, then Opportunity rank, then freshness tiebreak.
4. User selects a ticker that piques interest — say, AVGO. Opportunity page renders the three-score decomposition with drivers.
5. User wants deeper analysis. Opens Toolkit tab for AVGO.
   - Runs DuPont decomposition. Sees ROE decomposed into net margin × asset turnover × equity multiplier. Methodology block explains each factor. User notes that AVGO's ROE is driven primarily by margin, not by leverage.
   - Runs OLS regression: AVGO's 6-month forward returns regressed against sector momentum, revenue growth, and EV/EBITDA across a historical panel. Methodology block explains why OLS with White-robust standard errors is appropriate for cross-sectional panel data with potential heteroskedasticity. User reviews coefficients, p-values, diagnostic plots.
   - Runs Monte Carlo. Tool projects AVGO's 6-month price-path distribution under GBM with antithetic variates and under bootstrap resampling of historical returns. User sees that bootstrap shows a wider right tail than GBM, reflecting recent return non-normality.
6. User opens Qualitative tab for AVGO. LLM output renders:
   - Business Summary (with citations to AVGO's latest 10-K)
   - Moat Analysis (citations to three 10-Ks and one Obsidian note the user previously wrote about semi-equipment switching costs)
   - Supply Chain Notes (citations to Applied Materials and ASML 10-Qs and one earnings transcript the user clipped to Obsidian)
   - Key Risks (one cited to AVGO's 10-K risk factors section, one inferred from the corpus with a "Medium confidence" tier)
   - Relevant Metrics (cross-references to the scoring layer and the toolkit output)
7. User forms a thesis: "I believe semi-equipment sub-sector is undervalued for the next 12 months." User opens Basket Lab. Constructs basket: `{ASML: 0.30, AMAT: 0.25, LRCX: 0.25, KLAC: 0.20}`. Writes thesis rationale into the basket's notes field. Runs Basket Lab's aggregate view to see the p10/p50/p90 distribution of the basket under the same Monte Carlo parameters, and the basket-level DuPont.
8. User — separately and manually, in their TFSA — buys ASML, AMAT, LRCX, KLAC at those weights.
9. Over the next weeks/months, user periodically refreshes snapshots, revisits the basket in Signal Analytics, tracks score decay on constituents, and reviews calibration in Slice 3's Review page.

Every step of this workflow is supported by one of the seven layers. The layers compose into an integrated research environment; individually, any one layer is a partial tool.

---

## 3. Layer 1 specification — Data Ingestion

### 3.1 Scope

Acquire current and historical numeric data for the ticker universe. Produce normalized records consumed by the Snapshot Registry.

### 3.2 Universe

Initial universe: 31 tickers from the original slice spec (NVDA, MSFT, GOOGL, AMZN, META, AAPL, CAT, DE, UNP, JPM, GS, V, UNH, JNJ, LLY, COST, WMT, HD, XOM, CVX, AMD, AVGO, ASML, TSM, MELI, NOW, CRWD, WDAY, SNOW, PLTR, UPST). Sectors span Tech, Industrials, Financials, Healthcare, Consumer, Energy. Universe is extensible; the schema tolerates arbitrary tickers as long as the provider supports them.

### 3.3 Provider stack

**Primary provider: `yfinance` (Python wrapper over Yahoo Finance public endpoints).**

Chosen for v1.5 because it is free, requires no API key, and covers the full universe for the fields we need (prices, fundamentals, balance sheet snapshots, cash flow statements). Known limitations:

- **Rate-limit behavior is undocumented.** Yahoo throttles aggressive callers. Ingestion must include jittered delays between tickers (2–5 seconds baseline) and exponential backoff on silent failures (DataFrames returned with NaN across the board).
- **Terms of Service ambiguity.** Yahoo's ToS prohibits automated data extraction for redistribution. For personal use by the developer, this is low-risk but not zero-risk. Signal Analytics is not deployed to any public URL with automated ingestion; if it is ever deployed to Streamlit Community Cloud for cohort review, the ingestion runs on the developer's local machine and pushes static snapshot files to the deployed app.
- **Data quality variance by field.** Prices and basic ratios are reliable. Free cash flow, ROIC, gross margin stability, and quality-of-earnings metrics are derived and may be incomplete for some tickers. Ingestion records `sources` per sub-block, mapping to tier-classification ('company_10q', 'exchange_close', 'consensus_estimate', 'yfinance_derived') so downstream Data Confidence scoring can weight accordingly.
- **No point-in-time fundamentals.** yfinance returns current-as-shown-today numbers. Historical fundamentals reflect subsequent restatements. For backtest purposes (Slice 3) this creates survivorship and restatement bias; the backtest module will document this limitation explicitly and the Financial Modeling Prep integration below will address it when budget permits.

**Secondary provider: Financial Modeling Prep (FMP) — activation deferred.**

FMP offers point-in-time fundamentals on a paid tier (approximately $15–50/month depending on usage). The ingestion layer exposes a `Provider` interface; FMP integration slots in without changing the snapshot schema or downstream consumers. Activated when: (a) the backtest layer needs point-in-time data and yfinance's restated-history bias produces misleading walk-forward results, or (b) yfinance rate-limit or ToS concerns escalate.

**Tertiary providers for specialty data:**

- **Alpha Vantage** — free tier (25 calls/day, 500 on $50/month tier). Useful for intraday data or specific technical indicators if needed.
- **Polygon.io** — free tier for basic end-of-day data. Useful for cross-checking yfinance price data quality.
- **SEC EDGAR direct** — for 10-K and 10-Q filings feeding the LLM corpus. See `MODEL_SPEC.md` §4 for ingestion pipeline.

Tertiary providers are opt-in per analysis type, not required for the core Layer 1 snapshot flow.

### 3.4 Ingestion script

Location: outside the Streamlit runtime, in a separate `tools/ingest_snapshot.py` script at the project root. Runs on demand (user invokes, or scheduled via cron/Task Scheduler). Takes a snapshot date argument (default: today's UTC date). Outputs a complete set of feature bundles under `fixtures/market_snapshots/{YYYY-MM-DD}/feature_bundles/{TICKER}.json` matching the existing schema.

Script includes:
- Jittered rate limiting (2–5 seconds between tickers)
- Retry with exponential backoff on empty DataFrames
- Per-ticker logging of field coverage and source tiers
- Post-ingestion validation: every produced bundle parses via the existing Pydantic schema
- Manifest generation matching the existing `fixtures/manifest.json` shape, with an added `provider` field ('yfinance') and an `ingested_at` timestamp

Script is treated as a one-off tool, not a runtime artifact. It does not live under `build/investor_decision_engine/`. It lives at the scratch-tree level for execution convenience.

### 3.5 Non-goals for Layer 1

- Does not stream. Does not maintain a live connection to any provider.
- Does not include alternative data (supply-chain maps, insider transactions, satellite imagery, credit-card panel data). These are out of scope for the numeric data layer; any analogous content feeds the LLM corpus, not the feature bundle schema.
- Does not attempt to reconcile discrepancies between providers. If yfinance disagrees with FMP on NVDA's Q3 revenue, the ingestion script records both with their provenance and lets downstream Data Confidence scoring weight them.

---

## 4. Layer 2 specification — Snapshot Registry

### 4.1 Scope

The Snapshot Registry is the source-of-truth for which snapshots exist, when they were captured, from which provider, and what state they reflect. It is a deliberately simple, append-only structure: snapshots are created, never modified, never deleted by the application (the user can manually delete a snapshot directory if they choose, but the app does not).

### 4.2 Schema

`data/snapshot_registry.py` (from Slice 3 prompt `32_snapshot_registry.md`) defines:

- `SnapshotDescriptor` — `snapshot_id`, `captured_at`, `provider`, `universe_size`, `files_written`, `files_expected`, `ingest_status`, `manifest_path`.
- `list_snapshots() -> list[SnapshotDescriptor]` — enumerates all snapshots under `fixtures/market_snapshots/` by reading each subdirectory's `manifest.json`.
- `load_snapshot(snapshot_id: str) -> SnapshotDescriptor` — returns the descriptor for a specific snapshot.
- `latest_snapshot() -> SnapshotDescriptor` — returns the most recent snapshot by `captured_at`.

### 4.3 Refresh semantics

Triggered from the Snapshot Refresh page (what was labeled "Live" in the original slice spec; reframed here). User clicks a button. The application:

1. Confirms the refresh action with a modal ("This will ingest current market data and create a new snapshot. Previous snapshots remain available. Proceed?").
2. On confirmation, invokes the ingestion script as a subprocess (or via an internal function call if scripts are inlined).
3. Renders a progress indicator during ingestion (target duration: 2–5 minutes for 31 tickers at polite rate-limiting).
4. On completion, updates the registry, reloads the latest snapshot into session state, and returns the user to the Home or Radar page.
5. The banner on every page updates to reflect the new `snapshot_id` and `captured_at` timestamp.

The refresh action is the only way the user creates new snapshots from within the app. The ingestion script can also be run externally (from the command line), which creates snapshots that the registry picks up on next app startup.

### 4.4 Reframing "Live" page

The original slice spec labels one of the routes `Live` with a banner reading "Monitoring against snapshot from {date}. Not live." The semantic intent is identical to what Signal Analytics means by Snapshot Refresh. The route will be retained with its original name (`6_Live.py`) for slice-spec compatibility, but its user-facing label in the Streamlit sidebar will be "Snapshot Refresh" and the route's primary action button will be "Refresh Snapshot" rather than any live-streaming metaphor.

### 4.5 Non-goals for Layer 2

- Does not mutate snapshots. Once a snapshot is written to disk, the application treats it as immutable.
- Does not auto-refresh on any schedule. The user explicitly initiates every refresh.
- Does not maintain a "most recent" snapshot pointer that updates in real time. The user is always looking at a specific, timestamped snapshot; if they want a newer one, they refresh.

---

## 5. Layer 3 specification — Three-Score Evaluation Engine

### 5.1 Scope

Per ticker per snapshot per persona, produce three independent scores: Opportunity, Break Risk, Data Confidence. Each is a rules-based deterministic function of the `FeatureBundle` and the persona's `WeightProfile`. Scores never blend.

### 5.2 Already-built components

- `core/payloads.py` (Prompt 1) — ScoreComponent, ScorePayload, FeatureBundle, Driver, FreshnessMeta, ScoreStatus.
- `core/engine_mode.py` (Prompt 2) — EngineMode locked to `PERSONAL_VALIDATION_ONLY`.
- `scoring/opportunity.py` (Prompt 6, patched) — five-rule scorer, persona-conditioned, proportional-fire degradation.
- `scoring/break_risk.py` (Prompt 7) — six-rule scorer, persona-conditioned, proportional-fire degradation.
- `scoring/data_confidence.py` (Prompt 8, awaiting fix) — source-tier + freshness + completeness rules; currently over-caps at 40.0 on stale-quality and does not emit DEGRADED status on partial-coverage bundles.

### 5.3 Yet-to-build components (Prompts 9–15)

- `scoring/engine.py` + `scoring/drivers.py` + `scoring/no_composite_guard.py` (Prompt 9) — composition layer that produces a `ScorePayload` by calling all three scorers on a bundle+persona. Applies the gated-sort rule for Radar ranking. The `no_composite_guard` module is the structural enforcement: it exposes a decorator or function that any code attempting to combine score components into a scalar must trigger, and it raises `CompositeScoreLockViolation`.
- `state/session.py` (Prompt 10) — sole owner of `st.session_state` access, per Boundary 6.
- Core components (Prompt 11) — score trio renderer, research-only banner, compliance banner, freshness chip.
- App shell (Prompt 12) — `app.py`, route registration, global banners.
- Home page (Prompt 13) — snapshot summary, universe overview, recent changes.
- Radar page (Prompt 14) — gated-sort rendering of the universe.
- Opportunity page (Prompt 15) — per-ticker drill-down, driver attribution, score trio.

### 5.4 Pending fix on Prompt 8

The Data Confidence scorer currently returns `status=OK` for every ticker even when two of four content blocks are null. The fix applies the same proportional-fire contract used in the other two scorers: count sub-rules fired vs total, emit DEGRADED when fewer than all fire, emit UNAVAILABLE when >50% fail to fire. Plus a separate decision on the 30-day staleness cap (ratify as intentional with an explicit constant name and docstring, or revert to the 7-day value and adjust fixtures). The fix is the next execution step after this spec freeze lands.

### 5.5 Non-goals for Layer 3

- Does not combine scores into a scalar. Ever. Under any framing.
- Does not consume external signals (sentiment, social media, alternative data) — those live in the LLM layer, not here.
- Does not require the Quantitative Toolkit or LLM layer to function. The three-score engine is a standalone deliverable.

---

## 6. Layer 4 specification — Quantitative Analysis Toolkit

### 6.1 Scope

User-driven quantitative techniques applied to individual tickers or baskets. The toolkit is invoked manually — the user selects a technique from a menu, configures parameters, runs, and reads the output. Nothing runs automatically on page load.

### 6.2 Committed v1.5 techniques

**Monte Carlo simulation.** Two variants:

1. **Geometric Brownian Motion (GBM) with antithetic variates.** Projects price paths forward using `dS/S = μ dt + σ dW` with `μ` and `σ` estimated from historical returns. Antithetic variates pair each simulated path with its sign-flipped counterpart for variance reduction. Output: distribution of terminal prices at user-specified horizon (default 6 months), rendered as a density plot with p10/p50/p90 markers.
2. **Bootstrap resampling from historical returns.** Resamples daily returns with replacement from the last N years (user-configurable, default 5 years), reconstructs price paths, reports the terminal distribution. Strength: captures non-normal return distributions. Weakness: assumes the past return distribution continues to hold.

Methodology block renders alongside the output explaining: (a) what GBM assumes (normal log-returns, constant volatility), (b) what bootstrap assumes (return distribution stability), (c) when each is preferred, (d) the specific parameters used for this run.

**DuPont decomposition.** Two variants:

1. **Three-factor:** ROE = Net Margin × Asset Turnover × Equity Multiplier.
2. **Five-factor extended:** ROE = Tax Burden × Interest Burden × Operating Margin × Asset Turnover × Equity Multiplier.

Rendered as a horizontal decomposition showing each factor's magnitude, alongside sector-peer comparisons where available. Methodology block explains what each factor isolates and what changes in each factor imply about the business.

**OLS regression with methodology-explained reasoning.** User selects:
- Dependent variable (forward return over N months, cross-sectional across the universe or time-series for a single ticker)
- Independent variables (from the feature bundle set or derived features)
- Regression type (OLS is default; tool explains when ridge/LASSO/quantile/logistic would be preferred and offers them as alternatives)

Output includes:
- Coefficient table with White heteroskedasticity-robust standard errors, p-values, 95% CIs
- Diagnostic tests: Durbin-Watson (autocorrelation), Breusch-Pagan (heteroskedasticity), Jarque-Bera (normality of residuals), Variance Inflation Factors (multicollinearity)
- Residual plots and Q-Q plot
- R² and adjusted R²
- Methodology block explaining why OLS was appropriate, what the diagnostic tests say about the assumptions, what the user should conclude (and, equally important, what the user should **not** conclude — e.g., "a statistically significant coefficient on revenue_growth_yoy does not mean revenue growth causes returns; it means it is correlated under this specification over this sample")

### 6.3 Methodology grounding

Techniques and methodology notes draw from:

- **MBAN 5570 Financial Analytics** (Dr. Rahaman, Saint Mary's University) — OLS, diagnostic testing, regression interpretation, financial time-series analysis.
- **MBAN 5540 Prescriptive Analytics** (Dr. Taghavi, Saint Mary's University) — decision analysis, Monte Carlo in the optimization context, Markov chains (relevant for regime analysis in future Layer 7 work).
- **MBAN 5560 ML & AI** — the regression-type-selection logic (OLS vs LASSO vs ridge vs ensemble) draws from the methods-vs-problem routing patterns developed in this course.
- **Rpubs publications at rpubs.com/Gshklanka** — referenceable worked examples of OLS diagnostics, ML classification pipelines, temporal-split validation. These are methodology references, not code to be copied. Implementations in Signal Analytics are purpose-built for the financial-analytics context and the Streamlit rendering target.
- **MBAN Toolkit Dashboard (github.com/GavinShklanka/mban-toolkit-dashboard)** — the governance layer describing methods, evidence tiers, and method-to-problem routing. Signal Analytics' toolkit implementations will respect the governance and risk categorizations described there (e.g., "do not use regression coefficients from a small sample as if they were causal evidence").

### 6.4 Technical implementation

- Python implementations use `statsmodels` for OLS (with White SE), `numpy` + `scipy` for Monte Carlo, and custom pandas/numpy code for DuPont.
- Each technique module lives under `toolkit/` in the build tree (`toolkit/monte_carlo.py`, `toolkit/dupont.py`, `toolkit/ols_regression.py`). Each module exposes a pure function taking a configuration object and returning a result dataclass.
- Streamlit rendering lives under `pages/` with a dedicated toolkit page per technique, or a unified `pages/N_Toolkit.py` with technique selection tabs. Page structure will be decided in the product-scoping conversation at Slice 1/2 boundary.

### 6.5 Non-goals for Layer 4

- Does not auto-run on page load. User selects, configures, runs.
- Does not produce buy/sell signals from technique output. A regression coefficient is a statistic; it is not a recommendation.
- Does not integrate with order execution. Nothing the toolkit produces can be clicked to execute a trade. There is no trade to execute.
- Does not generate automated reports that combine multiple techniques into a "thesis summary." Each technique's output is separate. The user composes their own thesis from the outputs.

---

## 7. Layer 5 specification — Qualitative LLM Layer

Full specification in `MODEL_SPEC.md`. Summarized here for completeness:

- 7B open-weights model (Llama 3.1 8B or Qwen 2.5 7B) at AWQ 4-bit quantization
- Phase 1: hosted inference via Together AI or Fireworks (~$0.18/M tokens, target <$30/month at personal-scale usage)
- Phase 2 (planned, not committed): self-hosted on Mac Mini when purchased
- RAG architecture over SEC EDGAR 10-K/10-Q filings (primary) and curated Obsidian vault (secondary, weighted higher)
- Narrow output scope: Business Summary, Moat Analysis, Supply Chain Notes, Key Risks, Relevant Metrics
- Every claim cites a source document
- Failure-closed: insufficient sources → "Insufficient sources" message, not speculation
- Explicit forbidden outputs: no price targets, no buy/sell labels, no allocation recommendations, no thesis generation

---

## 8. Layer 6 specification — Basket Construction Module

### 8.1 Scope

Baskets are user-constructed, named, persistent aggregations of (ticker, weight, rationale) tuples. The user creates baskets to represent thesis-level views — sector bets, factor exposures, structural hypotheses — and holds the constituent tickers themselves in their own brokerage account at the weights they specified.

### 8.2 Schema

Inherited from the slice specs (Slice 3, `59_basket_lab_schemas.md`):

- `BasketDefinition` — `basket_id`, `name`, `description`, `constituents: list[BasketConstituent]`, `created_at`, `snapshot_id_created`, `notes`.
- `BasketConstituent` — `ticker`, `weight_allocation`, `rationale` (renamed from `conviction_rationale` in the Prompt 1 fix), `added_at`.
- `BasketSnapshot` — `basket_id`, `snapshot_id`, distributions only (`opportunity_p10/p50/p90`, `break_risk_p10/p50/p90`, `data_confidence_p10/p50/p90`), status counts. `__post_init__` asserts no scalar score field. This is load-bearing architecture; the basket layer never produces a single scalar "basket score."
- `BasketShadowPosition` — `basket_id`, `follower_user_id` (always `"self"` in Signal Analytics deployment), `shadow_capital_notional`, `created_at`. Note: field is named exactly `shadow_capital_notional`. Never aggregated across `follower_user_id` values — no `SUM`, no `GROUP BY`, no `total_capital_following()` function anywhere.

### 8.3 UI flow

- Basket Lab page (Slice 3, `59_basket_lab.md`) includes six components: basket list, basket detail, cluster compare, basket construction form, shadow participation controls, basket context panel.
- Construction form: user names the basket, enters a rationale paragraph, adds tickers one at a time with weights and per-ticker rationales. Weights need not sum to 100% (weights represent the user's conviction-relative allocation; the aggregate may be less than 100% if the user wants dry powder in the basket's thesis).
- Detail view: renders the basket's constituents, aggregate distribution view (not a scalar score — p10/p50/p90 across constituents for each of the three scores), and a basket-level DuPont and Monte Carlo (calling Layer 4 techniques on the aggregate).
- Shadow participation controls: single-user version. User enters "If I were to allocate $X to this thesis, my shadow capital notional would be $X." The field is called "Shadow capital notional" verbatim.

### 8.4 Export

Export-to-PDF produces a one-page basket summary: name, rationale, constituents with weights and per-ticker rationales, aggregate distribution view, created date, snapshot-at-creation reference. The PDF carries the research-only banner and the compliance footer. The user brings this PDF (or transcribes the weights) to their brokerage to execute the basket.

### 8.5 Non-goals for Layer 6

- Not a fund, not a product, not an investment vehicle. These terms are forbidden in all UI copy per §5.3 of the README.
- Not executable. The app never places an order. Export-to-PDF is the only artifact.
- Not pooled. Single-user deployment. `follower_user_id` is always `"self"`.
- Not socially aggregated. No cross-user shadow position summation.
- Not labeled as a basket-level composite score. Aggregate view uses distributions and status counts only.

---

## 9. Layer 7 specification — Backtest / Walk-Forward / Calibration / Governance

Scope preserved from original slice spec plans (Slice 3 Review module, Slice 4 Validation module). Key architectural commitments:

- **Walk-forward analysis** across snapshot history. Requires enough historical snapshots that this becomes meaningful — bootstraps into utility as the user's snapshot library grows.
- **Calibration analysis:** did tickers flagged DEGRADED actually underperform those flagged OK? Did high-Opportunity tickers actually return more than low-Opportunity? Renders calibration curves with sample-size gating (refuses to plot a curve with fewer than N observations).
- **False-confidence analysis:** explicitly seeded with losing entries in the demo journal. Catches the tendency to remember wins and forget losses.
- **Bucket analysis, persona & regime slices, basket review, overlay uplift** — per the original Slice 3 Review page scope.
- **Four validation gates** (Performance, Process, Product, Legal/Compliance) — independent, per-gate status levels, no aggregate score. Per Boundary 10.
- **Quarter-packet audit bundles** — fixed-structure PDF generated quarterly summarizing the quarter's scoring decisions, basket creations, review findings, gate statuses. Versioned gate config pinned to the quarter-start version.

---

## 10. Phasing and Decision Gates

### 10.1 Phase 1 — Slice 1 completion on current scaffolding (immediate)

- Prompt 8 fix (Data Confidence DEGRADED-status bug + staleness cap decision)
- Prompts 9–15 (engine driver, state, components, app shell, Home, Radar, Opportunity)
- Deliverable: runnable Streamlit app with three-score engine visible, three real pages (Home, Radar, Opportunity), seven placeholder pages
- Data layer: current random fixtures
- Timeline: 1–2 weeks of focused execution
- Decision gate at exit: does the three-score architecture render correctly with meaningful differentiation? If yes, proceed to Phase 2. If no, identify scorer or engine defects before continuing.

### 10.2 Phase 2 — Data layer rework (Slice 1/2 boundary)

- Build `tools/ingest_snapshot.py` with yfinance integration
- Generate real snapshot for current date, archive random snapshot as historical example
- Re-run Prompts 6, 7, 8 scorers against real data — should work unchanged; differences in score values are expected and acceptable
- Update Data Confidence scoring to reflect yfinance's source-tier reality (yfinance-derived fields are tier-2, not tier-1)
- Timeline: 1 focused week
- Decision gate at exit: do scorers produce credible results on real data? If PLTR still comes out with a coherent Opportunity score on real data (where its actual fundamentals may look quite different from the random fixture), we have a working data layer. If nothing looks right, diagnose ingestion or scorer before continuing.

### 10.3 Phase 3 — Product-scoping conversation (Slice 1/2 boundary, after Phase 2)

Scheduled decision point, not an automatic next step. Revisit whether the original Slice 2 scope (Allocation, Execute, Portfolio pages) matches Signal Analytics' expanded vision, or whether Slice 2 should be reorganized around:

- **Option A (preserve original slice plan):** build Allocation/Execute/Portfolio as originally specified, with Signal Analytics re-branding and the basket-not-fund semantic lock. Quantitative Toolkit and LLM Layer slot in as Slice 5+ modules.
- **Option B (pivot to toolkit-first):** deprioritize Allocation/Execute/Portfolio, slot Quantitative Toolkit and Qualitative LLM Layer as Slice 2 and Slice 3 respectively. Allocation/Execute could collapse into a simplified "Decision Log" module that documents user actions rather than modeling them. Slice 4 Validation expands to include toolkit and LLM evaluation.
- **Option C (hybrid):** Slice 2 builds a slim Allocation/Execute/Portfolio surface plus one Quantitative Toolkit module (e.g., OLS regression) as an integrated demo. Slice 3 continues with Review/Walk-Forward/Basket Lab as planned. Slice 4 expands to include the remaining toolkit modules and the LLM layer.

Decision criteria:
- How central is the toolkit to the user's actual workflow after Phase 2? Do we find ourselves wanting to run Monte Carlo on real data more than we want to page through Allocation/Execute?
- Is the LLM layer ready to integrate (requires some prior Phase 4 work)?
- What does the cohort-partner review suggest prioritizing?

Recommendation at time of spec freeze: **Option C.** The original slice plan has architectural merit (Allocation/Execute/Portfolio is where the three-score architecture pays off in user-facing surface), and the toolkit + LLM modules add meaningful depth without replacing the structured-decision flow. But we defer the final decision to the actual Phase 3 conversation, informed by Phase 2 data-layer results.

### 10.4 Phase 4 — LLM layer prototype (parallel track, can begin during Phase 2)

Per `MODEL_SPEC.md` §9 phasing:
- Phase 4.1: RAG prototype — Obsidian vault → embedding → Qdrant → Together AI hosted inference → structured output rendered in Streamlit. 20–40 engineering hours. ~$10–30/month runtime cost.
- Phase 4.2: production-quality RAG — proper ingestion pipeline, evaluation harness, red-team on 30+ real tickers. 40–80 hours.
- Phase 4.3: self-host migration to Mac Mini — when Mac Mini is purchased. Eliminates per-query hosted cost. Adds latency and hardware-ownership responsibilities.
- Phase 4.4: fine-tuning (optional, deferred) — only if Phase 4.2 reveals systematic failure modes that prompting and retrieval cannot address.

### 10.5 Phase 5 — Slice 3 (Review / Walk-Forward / Basket Lab)

Per original slice plan with Signal Analytics re-scoping applied. Review page integrates toolkit outputs (calibration of scoring against toolkit-derived signals where applicable). Walk-forward analysis runs against real snapshot history (requires at least 6–8 snapshots to begin producing useful results).

### 10.6 Phase 6 — Slice 4 (Validation / Tests / Deploy)

Per original slice plan. Expands to include LLM-layer validation (citation accuracy audits, hallucination rate measurement on a held-out ticker set) and toolkit validation (Monte Carlo convergence checks, OLS specification audits).

---

## 11. What Signal Analytics is not — explicit non-goals

The non-goals below are stated once at product-vision level rather than repeated in each layer. Violating any of these is a product-identity failure, not merely a design choice.

1. **Not an execution platform.** No brokerage API integration. No order placement. No trade lifecycle management. Export-to-PDF is the only artifact the user takes outside the app.
2. **Not a pooled investment product.** No cross-user capital aggregation. No shared-basket subscription mechanics. No `SUM(shadow_capital_notional) GROUP BY basket_id`. The entire data model is single-user; the `follower_user_id` field exists for schema fidelity with the inherited slice specs and is always `"self"`.
3. **Not a personalized advice engine.** No output ever says "you should buy X." No output produces a priority-ordered action list. The three-score engine ranks tickers by a gated rule, which is a structured view, not a prescription.
4. **Not a thesis generator.** The LLM layer does not write "our investment thesis on AVGO is..." narratives. It renders structured sections (Business Summary, Moat, Supply Chain, Risks, Metrics) from cited sources. The user writes the thesis; the tool structures the inputs.
5. **Not a signal service.** No emailed alerts. No push notifications. No "score crossed threshold" triggers. The user opens the app when they want to research; the app does not interrupt the user.
6. **Not a robo-advisor or managed product.** No user onboarding, no risk-tolerance questionnaire, no automated rebalancing, no custody of capital. Signal Analytics is a single-user workbench, not a service offered to third parties.
7. **Not a hedge-fund-style research platform despite surface similarity.** The idiom of ticker scoring and basket construction resembles buy-side research infrastructure. Signal Analytics borrows patterns that are useful for the single-analyst research workflow; it does not borrow the pooled-capital, multi-user, institutional-client patterns that would change the tool's regulatory character.

---

## 12. Regulatory posture (normative)

Signal Analytics is not registered as an investment advisor, portfolio manager, exempt market dealer, or investment fund manager under any Canadian provincial securities legislation or any National Instrument (including NI 31-103, NI 41-101, NI 81-102, NI 81-105). This tool is used by its developer on their own registered retirement accounts for personal research purposes at a scale below any threshold triggering registration requirements. It is not a product, not a service offered to any person, and not a substitute for advice from a registered advisor. Anyone other than the developer and the reviewing MBAN 2026 cohort partner should not rely on any output from this tool for any investment decision.

This posture is reinforced by architectural invariants (no execution pathway, no pooled capital, no personalized advice language) rather than policy alone. The product cannot, as built, violate the posture without architectural changes visible in code review.
