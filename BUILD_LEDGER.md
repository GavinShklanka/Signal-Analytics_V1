# Signal Analytics — Build Ledger

**Version:** v1.0
**Created:** 2026-04-25 (resumption session, post Item A close-out)
**Status:** Canonical work-backlog. Single source of truth for everything from current state to fully-realized Signal Analytics per `PRODUCT_VISION.md`. Persistent across sessions; references rather than restates the spec freeze.

---

## 0. How to use this document

This is the working backlog. It is read-only against the spec freeze (`README.md`, `PRODUCT_VISION.md`, `MODEL_SPEC.md`, `SIGNAL_MODEL_SPEC.md`, `HANDOFF_2026-04-20.md`) and tracks what has been built, what is in flight, and what is sequenced for future sessions.

Read order when resuming a session:

1. `HANDOFF_2026-04-20.md` (drift discipline, comprehension protocol)
2. This document (`BUILD_LEDGER.md`) for current state and next task
3. The relevant block's referenced source spec (`slice-1-foundation/prompts/...` for Slice 1 work, `PRODUCT_VISION.md` sections for Blocks 2+, `SIGNAL_MODEL_SPEC.md` for Block 9)

Do not draft prompts for blocks not yet active. Drafting future prompts ahead of time produces stale work — the spec, the codebase, and the prior context shift over time. Each block's prompts get drafted when the block becomes active.

---

## 1. Status snapshot as of 2026-04-25

| Block | Description | Status | Estimated hours remaining |
|---|---|---|---|
| Block 1 | Slice 1 closeout (Prompts 12-15) | In progress: Item A sealed, Items B/C/D queued, Prompts 13-15 not started | 5-7 |
| Block 2 | Slice 1/2 boundary product-scoping | Not started, blocked on Block 1 | 1-2 |
| Block 3 | Real-data ingestion (Phase 2) | Not started, blocked on Block 2 | 17-25 |
| Block 4 | Quantitative Toolkit (Layer 4) | Not started, blocked on Block 3 | 29-54 (depending on enhancements) |
| Block 5 | Qualitative LLM Layer (Layer 5) | Not started, blocked on Block 3 | 73-103 (depending on enhancements) |
| Block 6 | Basket construction (Layer 6) | Not started, blocked on Blocks 1-3 | 32-38 |
| Block 6.5 | Investment journal as first-class module | Flagged v2 candidate | ~15 |
| Block 7 | Backtest, walk-forward, calibration (Slice 3) | Not started, blocked on Block 3 | 48 |
| Block 7.5 | Position-aware portfolio analytics | Flagged v2 candidate | ~12 |
| Block 8 | Validation gates and quarter packet (Slice 4) | Not started, blocked on Block 7 | 38 |
| Block 8.5 | Decision memos | Flagged v2 candidate | ~10 |
| Block 9 | R signal model parallel track (Path C) | Not started, blocked on Block 3, runs parallel to other blocks | 125 R + 10 Python |

**Total v1 scope (Blocks 1-8, no enhancements):** ~250 hours
**Total v1 with three v2-candidate enhancements promoted to v1:** ~287 hours
**Total full Path-C realized vision (Blocks 1-9 with enhancements):** ~412 hours

These estimates assume the audit-per-prompt discipline established in `HANDOFF_2026-04-20.md` and drift events that resolve in 1-2 rounds. Estimates carry compounding uncertainty over the full backlog and should be re-validated at each block boundary.

**Product-quality target: Reading 3 from coaching session 2026-04-24 — professional-grade for personal use.** Not a for-sale product (Reading 2 deferred indefinitely; would require legal/compliance restructuring outside engineering scope). Not minimum-viable (Reading 1 is the baseline, not the target). Build quality, design polish, and analytical rigor at the standard senior analysts use, while preserving regulatory posture per `README.md` S7.

---

## 2. Block 1 — Slice 1 closeout

**Scope.** Complete Prompts 12-15 to produce a runnable Streamlit app with three real pages (Home, Radar, Opportunity) and seven placeholders. First demonstrable artifact.

**Reference:** `slice-1-foundation/prompts/30_state/`, `slice-1-foundation/prompts/40_components/`, `slice-1-foundation/prompts/80_shell/` and equivalent paths under `slice-1-foundation/`. Source specs win on conflicts unless overridden by spec freeze.

**Prerequisites.** Comprehension acknowledgment ratified (done 2026-04-24). Spec freeze complete (done). Antigravity discipline restored after STOP CONDITION violation (done).

### Block 1 sequence

| Item | Description | Status | Coach time |
|---|---|---|---|
| 12-A | Narrow Prompt 12 verification mock | **Sealed 2026-04-25** | (done) |
| 12-B | Re-run full Prompt 12 verification block | Queued | ~15 min |
| 12-C | Fix sidebar branding "Investor Decision Engine" -> "Signal Analytics" at `build/investor_decision_engine/app.py` line 50, plus delete stray `app.py` at project root | Queued | ~20 min |
| 12-D | Seal Prompt 12 (final regression sweep) | Queued | ~15 min |
| 13 | Home page — `pages/1_Home.py` full implementation | Not started | 60-90 min |
| 14 | Radar page — `pages/2_Radar.py` full implementation | Not started | 90-120 min |
| 15 | Opportunity page — `pages/3_Opportunity.py` full implementation | Not started | 120-180 min |

### Block 1 enhancements (all in scope, included in time estimate)

- **Prompt 13 enhancement:** "What changed since last snapshot" card on Home page. Counts of tickers that moved Break Risk buckets, baskets that drifted past tolerance, theses that hit invalidation. Adds ~20 min to Prompt 13. **Decision: include.** Reasoning: cheap relative to structural work, genuinely useful as a recurring user signal.
- **Prompt 14 enhancement:** Column-level sort affordances on Radar with explicit visual indicator that gated sort is canonical. Lets analyst do "what-if I sorted by Opportunity alone" debugging view. Adds ~30 min to Prompt 14. **Decision: include.** Reasoning: analyst transparency aligns with Reading 3 product-quality target.
- **Prompt 15 enhancement:** "Compare against snapshot N-1" toggle on Opportunity page. Ghosted backdrop showing prior-snapshot scores and drivers. Adds ~45 min to Prompt 15. **Decision: include.** Reasoning: time-series awareness is a senior-analyst staple.

### Block 1 deliverable

Runnable Streamlit app at `streamlit run build/investor_decision_engine/app.py`. Three real pages plus seven placeholders. Random fixtures still in place. Demonstrable to Aidan and the architecture is provably visible.

### Block 1 exit criteria

- All five spec-freeze documents present at project root
- All four pages (`app.py`, Home, Radar, Opportunity) parse, import, and render with mocked Streamlit
- Boundary 1 (no composite) grep clean across all .py files
- Boundary 5 (research-only banner) verified on every page including placeholders
- Boundary 6 (`st.session_state` only in `state/session.py`) verified
- Forbidden-integration grep clean (no alpaca/yfinance/ib_insync imports anywhere)
- All six drift patterns from `HANDOFF` S3 tracked and clean across the closing prompts

---

## 3. Block 2 — Slice 1/2 boundary product-scoping

**Scope.** Per `PRODUCT_VISION.md` S10.3. Deliberate decision point between Path A (preserve original slice plan), Path B (pivot to signal-model-first), Path C (hybrid). Path C is the current ratified default per `SIGNAL_MODEL_SPEC.md` S0.3.

**Reference:** `PRODUCT_VISION.md` S10.3, `SIGNAL_MODEL_SPEC.md` S0.2 and S0.3.

**Prerequisites.** Block 1 complete and demonstrable.

### Block 2 sequence

This is a coaching conversation, not an Antigravity task.

1. Run the deployed Slice 1 app for 30+ minutes. Take notes on what works and what's missing.
2. Show Aidan if available. Capture his feedback.
3. Coaching session (60-90 min): walk through three paths with running app as evidence. Confirm Path C or pivot.
4. Update spec-freeze documents to reflect any decisions.
5. Sketch Block 3+ adjustments based on chosen path.

### Block 2 deliverable

Updated spec freeze. Confirmed Slice 2 scope. Updated `BUILD_LEDGER.md` (this document) with any sequencing changes for Blocks 3+.

---

## 4. Block 3 — Real-data ingestion layer (Phase 2)

**Scope.** Build `tools/ingest_snapshot.py` outside the Streamlit runtime. Hits Alpaca's market-data API (paper key in `.env`) for prices and basic fundamentals, falls back to yfinance for fields Alpaca doesn't cover. Same `FeatureBundle` schema, real numbers.

**Reference:** `PRODUCT_VISION.md` S3, S10.2.

**Prerequisites.** Blocks 1, 2 complete. Alpaca paper key in `.env` (done 2026-04-20).

### Block 3 sequence

| Sub-task | Description | Coach time |
|---|---|---|
| 3.1 | Provider abstraction (`tools/providers/base.py`) | ~3 hr |
| 3.2 | Alpaca implementation with `trading_endpoint_guard.py` (Boundary 13 enforcement) | ~4 hr |
| 3.3 | yfinance implementation with rate limiting and source-tier tagging | ~3 hr |
| 3.4 | Composite provider routing (Alpaca primary, yfinance fallback) | ~2 hr |
| 3.5 | Ingestion script (`tools/ingest_snapshot.py`) with manifest generation | ~3 hr |
| 3.6 | Fixture migration: replace random-seed fixtures with first real snapshot. Re-run scorers, verify exemplar tickers (PLTR, SNOW) still produce sensible degraded behavior on real data | ~2 hr |

### Block 3 enhancement (recommended)

**Historical backfill.** Generate 8-12 weekly snapshots going back ~3 months. Unlocks Block 7 (walk-forward analytics) when we get there. Adds ~4-8 hours but avoids re-doing this work later. **Decision: include unless rate limits make it impractical.**

### Block 3 deliverable

Streamlit app rendering real Alpaca/yfinance data. PLTR fundamentals are real. NVDA's revenue growth is from actual filings, not `random.uniform()`. Manifest documents per-field provenance.

### Block 3 architectural notes

- **Trading endpoint guard.** `tools/providers/alpaca_provider.py` imports only from `alpaca.data.*`, never from `alpaca.trading.*`. A pre-import guard module raises `BrokerageEndpointBoundaryViolation` if any code path attempts a trading import. This is the structural enforcement of Boundary 13 even when Alpaca's SDK technically supports trading.
- **Source-tier mapping.** Each field in the `FeatureBundle` carries a source tier: `tier_1` (`company_10q_*`, `exchange_close_*`), `tier_2` (`consensus_estimate_*`, `yfinance_derived`), `tier_3` (`scraped`, `proxy_imputed`). Data Confidence scorer already consumes this — Block 3 just needs to populate it correctly per provider.
- **Rate-limit posture.** yfinance: 2-5 second jittered delay between tickers, exponential backoff on empty DataFrames. Alpaca: respect documented rate limits in SDK, retry on 429 with backoff.

---

## 5. Block 4 — Quantitative Toolkit (Layer 4)

**Scope.** Three analyst-grade techniques surfaced as Streamlit pages. Per `PRODUCT_VISION.md` S6 and Signal Analytics Invariant 11 (methodology attribution).

**Reference:** `PRODUCT_VISION.md` S6.

**Prerequisites.** Block 3 complete (need real data for techniques to be meaningful).

### Block 4 sequence

| Sub-task | Description | Coach time |
|---|---|---|
| 4.1 | OLS regression module (`toolkit/ols_regression.py` + page) with White heteroskedasticity-robust SE, full diagnostic panel (Durbin-Watson, Breusch-Pagan, Jarque-Bera, VIF), residual plots, methodology block | ~12 hr |
| 4.2 | DuPont decomposition (`toolkit/dupont.py` + page) with three-factor and five-factor extended variants | ~6 hr |
| 4.3 | Monte Carlo (`toolkit/monte_carlo.py` + page) with GBM + antithetic variates and bootstrap resampling, both run side-by-side | ~8 hr |
| 4.4 | Toolkit integration: "Toolkit" tab on Opportunity page linking to pre-configured runs for current ticker | ~3 hr |

### Block 4 enhancements (recommended for Reading 3 product-quality target)

- **Factor exposure attribution.** Fama-French 3-factor or 5-factor decomposition for a basket or single ticker. Senior analyst staple. Adds ~10 hr. **Decision: include in v1.**
- **Valuation triangulation panel.** Single-ticker synthesis showing DCF (with WACC and terminal-growth sensitivity), trading multiples vs sector, Monte Carlo terminal price distribution side-by-side with methodology comparing where each method wins. Adds ~15 hr. **Decision: include in v1.**

**Block 4 total with both enhancements: ~54 hours.**

---

## 6. Block 5 — Qualitative LLM Layer (Layer 5)

**Scope.** Per `MODEL_SPEC.md`. Llama 3.1 8B Instruct via Together AI hosted inference, RAG over SEC EDGAR 10-K/10-Q corpus plus curated Obsidian vault. Structured TickerBrief output with cite-or-fail discipline. Pre-render forbidden-output linter.

**Reference:** `MODEL_SPEC.md` (entire document).

**Prerequisites.** Block 3 complete (real ticker data available). Obsidian vault decision: do you maintain one? If yes, Khoj integration per `MODEL_SPEC.md` S4.4. If no, SEC EDGAR alone is the corpus.

### Block 5 sequence (Phase 4.1 + 4.2 per MODEL_SPEC S9)

| Sub-task | Description | Coach time |
|---|---|---|
| 5.1 | SEC EDGAR ingestion pipeline (`corpus/sec_ingestion.py`). 31 universe tickers x (1 x 10-K + 8 x 10-Qs) = 279 filings, ~28k chunks total | ~12 hr |
| 5.2 | Obsidian integration via Khoj (or custom retrieval if Khoj fails) | ~6 hr |
| 5.3 | Vector store and embedding pipeline. Local Qdrant in Docker, `bge-small-en-v1.5` embeddings | ~6 hr |
| 5.4 | LLM client abstraction (`llm_layer/client.py`). Together AI hosted inference via OpenAI-compatible SDK. Environment-driven endpoint selection for Phase 2 self-host migration | ~4 hr |
| 5.5 | Retrieval pipeline (`llm_layer/retrieval.py`). Hybrid retrieval, similarity threshold gating, Obsidian x1.5 weighted ranking | ~8 hr |
| 5.6 | Structured output schemas (`llm_layer/schemas.py`). Pydantic-validated TickerBrief, MoatAnalysis, SupplyChainNotes, KeyRisks, RelevantMetrics | ~4 hr |
| 5.7 | Prompt construction (`llm_layer/prompts.py`). Section-specific templates routing retrieved chunks into structured calls | ~6 hr |
| 5.8 | Pre-render linter (`llm_layer/linter.py`). Forbidden term registry, citation discipline, JSON schema enforcement | ~6 hr |
| 5.9 | Failure-closed contract (`llm_layer/budget.py`). Cost tracking, monthly budget cap, automatic disable | ~3 hr |
| 5.10 | Streamlit integration. New page `pages/N_Ticker_Brief.py` plus call-out from Opportunity page | ~6 hr |
| 5.11 | Phase 4.2 evaluation harness (`MODEL_SPEC.md` S8). Hold-out ticker set, ground-truth annotation by user, metrics: citation accuracy, hallucination rate, error rate, coverage | ~12 hr coaching + user annotation time |

### Block 5 enhancements (recommended for Reading 3 product-quality target)

- **Supply chain visualization.** Interactive directed graph rendering SupplyChainNotes from TickerBrief. NVDA's upstream connects to TSMC, ASML, AMAT. Click TSMC and see other tickers with TSMC dependency. Adds ~20 hr. **Decision: include in v1.**
- **Analyst notes back-feed.** Inline "annotate" button on TickerBrief opens an Obsidian note with structured fields. Save closes and re-indexes the vault. Adds ~10 hr. **Decision: include in v1.**

**Block 5 total with both enhancements: ~103 hours.**

### Block 5 budget guardrails

- Together AI hosted inference: .18 per 1M input + output tokens. Expected -30/month at personal-scale usage.
- Phase 4.1 prototype: ~ one-time (embeddings + initial development tokens).
- Monthly cumulative cost displayed on settings page. Auto-disable at /month per `MODEL_SPEC.md` S10.3.
- Phase 4.3 Mac Mini self-host migration deferred until either (a) hosted costs exceed /month consistently or (b) Mac Mini is purchased for other reasons.

---

## 7. Block 6 — Basket construction (Layer 6)

**Scope.** Per `PRODUCT_VISION.md` S8 and Signal Analytics Invariant 13 (baskets never execute).

**Reference:** `PRODUCT_VISION.md` S8.

**Prerequisites.** Blocks 1-3 complete. Block 4 optional (enables basket-level toolkit views).

### Block 6 sequence

| Sub-task | Description | Coach time |
|---|---|---|
| 6.1 | Basket schemas and persistence (`data/basket_persistence.py`). JSON-on-disk, schema per slice spec | ~6 hr |
| 6.2 | Basket Lab page (`pages/N_Basket_Lab.py`) per `PRODUCT_VISION.md` S8.3. Six components: list, detail, cluster compare, construction form, shadow participation, context panel | ~12 hr |
| 6.3 | Basket-level toolkit integration. Run Monte Carlo and DuPont on basket aggregate | ~6 hr |
| 6.4 | PDF export. Single-page basket summary with constituents, weights, rationales, distribution view, snapshot reference, research-only banner, compliance footer | ~8 hr |

### Block 6 enhancement (recommended)

**Rebalance tool.** Given target weights and current shadow positions, produces print-friendly trade list with quantities and price targets that user takes to their brokerage. Per Boundary 13 it does NOT execute. Adds ~6 hr. **Decision: include in v1.**

**Block 6 total with enhancement: ~38 hours.**

---

## 8. Block 7 — Backtest, walk-forward, calibration (Slice 3)

**Scope.** Per `PRODUCT_VISION.md` S9. Requires substantial historical snapshot library (Block 3 backfill enhancement helps here).

**Reference:** `PRODUCT_VISION.md` S9.

**Prerequisites.** Blocks 1-3 complete. Block 3 historical backfill strongly recommended.

### Block 7 sequence

| Sub-task | Description | Coach time |
|---|---|---|
| 7.1 | Snapshot registry expansion (`data/snapshot_registry.py`) with cross-snapshot analytics | ~6 hr |
| 7.2 | Walk-forward page (`pages/N_Review.py`) with per-ticker score evolution, regime-conditional aggregates | ~12 hr |
| 7.3 | Calibration analysis. Did DEGRADED actually degrade? Sample-size-gated calibration curves | ~10 hr |
| 7.4 | False-confidence analysis. Seeded with losing entries from journal | ~8 hr |
| 7.5 | Bucket analysis, persona slices, basket review per Slice 3 spec | ~12 hr |

**Block 7 total: ~48 hours.** Dependent on having 6-12 months of snapshot history to be meaningful.

---

## 9. Block 8 — Validation gates and quarter packet (Slice 4)

**Scope.** Per `PRODUCT_VISION.md` S9 invariant 10. Four independent validation gates, no aggregate. Quarterly PDF audit bundle with fixed structure.

**Reference:** `PRODUCT_VISION.md` S9.

**Prerequisites.** Block 7 complete.

### Block 8 sequence

| Sub-task | Description | Coach time |
|---|---|---|
| 8.1 | Four-gate framework (`validation/gates.py`). Independent GateStatus per gate | ~10 hr |
| 8.2 | Validation Dashboard page. Four gate cards plus six panels: Quarter Summary, Rule Adherence, Score Usefulness, Benchmark Awareness, Mistake Analysis, Confidence Honesty | ~16 hr |
| 8.3 | Quarter packet generator (`validation/quarter_packet.py`). PDF with fixed structure. Pinned gate config | ~12 hr |

**Block 8 total: ~38 hours.**

---

## 10. Block 9 — R signal model parallel track (Path C realization)

**Scope.** Per `SIGNAL_MODEL_SPEC.md`. Separate R repository. Walk-forward + purged-embargoed CV, rank-IC evaluation, parquet output for Streamlit consumption per `SIGNAL_MODEL_SPEC.md` S0.3 data contract.

**Reference:** `SIGNAL_MODEL_SPEC.md` (entire document).

**Prerequisites.** Block 3 complete (real data flowing). Block 1 complete (Streamlit reading layer exists for Path C integration).

### Block 9 sequence (R work, separate codebase)

| Sub-task | Description | Time |
|---|---|---|
| 9.1 | R project scaffold with renv, tidymodels, parquet I/O | ~8 hr |
| 9.2 | Regime detection (Layer 1). VIX-based volatility regime, sector rotation signals, online-computable | ~16 hr |
| 9.3 | Feature engineering (eleven families + five primitives per `SIGNAL_MODEL_SPEC.md` S5). Each family is its own module | ~60 hr |
| 9.4 | Modeling layer. Ridge baseline, regime as soft probability | ~20 hr |
| 9.5 | Validation and rank-IC evaluation per `SIGNAL_MODEL_SPEC.md` S7 | ~15 hr |
| 9.6 | Output writer to parquet matching `SIGNAL_MODEL_SPEC.md` S0.3 schema | ~6 hr |
| 9.7 | Streamlit integration on consumer side: `data/signal_loader.py` plus Opportunity-page panel | ~10 hr Python coaching |

**Block 9 total: ~125 hours R + ~10 hours Python coaching.** R work is substantially yours, not coaching-driven; it's the analytical work you've built muscle for since MBAN 5570.

---

## 11. v2-flagged enhancements (deferred from v1 scope)

Three enhancements that strengthen Signal Analytics for senior-analyst use but are deferred from v1 to avoid expanding the time-to-first-deliverable. Each can be promoted to v1 mid-build if priorities shift.

### Block 6.5 — Investment journal as first-class module (deferred)

**Scope.** A real investment journal with entries that capture thesis, entry conditions, invalidation level, position notional. Over time entries get marked closed with realized return. Persistent, queryable, exports.

**Reference:** PRODUCT_VISION mentions "Save to journal as researched" as one of the three Execute-page button labels. The journal is implied but not specced.

**Why deferred:** Requires its own schema, persistence, page, and export logic. Real investment journal is genuinely useful and is what makes Block 7's false-confidence analysis work properly, but is a substantial standalone module.

**Estimated time:** ~15 hr.

**Promotion criteria:** Promote to v1 if Block 7 work begins and the placeholder journal isn't sufficient for false-confidence analysis. Or promote sooner if you find yourself wanting to capture thesis-and-invalidation in a structured way during Block 1-6 work.

### Block 7.5 — Position-aware portfolio analytics (deferred)

**Scope.** Correlation analysis across user positions. Effective concentration computation. Overlapping factor exposures flagged. Distinguishes Signal Analytics from generic ticker-watch tools.

**Reference:** Not in current spec freeze.

**Why deferred:** Senior-analyst-grade addition that's directly responsive to Reading 3 product-quality target, but requires real position data (not just shadow positions in baskets). Cleaner to add after Block 7 has historical position context.

**Estimated time:** ~12 hr.

**Promotion criteria:** Promote to v1 if you find yourself manually doing this analysis on top of Signal Analytics' output, or if Aidan asks for it during Block 2 review.

### Block 8.5 — Decision memos (deferred)

**Scope.** One-page document generator summarizing why you took a position. Includes three-score values, top drivers, qualitative brief excerpts, your annotations, explicit invalidation criteria. The artifact a senior analyst takes to a Monday-morning team meeting.

**Reference:** Not in current spec freeze.

**Why deferred:** Synthesis layer that depends on Blocks 5 (qualitative briefs), 6 (basket construction), and 6.5 (journal entries) being in place. Builds cleanly only after those land.

**Estimated time:** ~10 hr.

**Promotion criteria:** Promote to v1 once Block 5 and Block 6 are sealed. By then the synthesis is mechanical and the value is high.

---

## 12. Sequencing decisions and rationale

### Recommended path to first demonstrable artifact (Aidan can use it)

**Path:** Block 1 -> Block 2 -> Block 3 -> Block 4 sub-task 4.1 only (OLS).

**Time:** ~25-35 coaching hours.

**Why this minimum:** OLS plus real data is enough to do non-trivial analysis. Senior analysts can run a regression and read the diagnostics. DuPont and Monte Carlo are valuable but not critical for the first demonstrable cut.

### Recommended path to "Signal Analytics is genuinely useful as a research tool"

**Path:** Blocks 1-5 core scope (no enhancements).

**Time:** ~100-130 coaching hours.

**Why this milestone:** All three layers (rules-based scoring, quantitative toolkit, qualitative LLM) work end-to-end. User can score a ticker, run regression on it, and read a cited moat analysis. The product is observably more capable than free alternatives.

### Recommended path to v1 product per Reading 3

**Path:** Blocks 1-6 with all enhancements.

**Time:** ~170-200 coaching hours.

**Why this is v1:** Adds basket construction with PDF export, position-aware analytics (if promoted), valuation triangulation, supply chain visualization, analyst notes back-feed. Product is professional-grade for personal use.

### Recommended path to fully-realized Signal Analytics (Path C)

**Path:** Blocks 1-9 with all enhancements.

**Time:** ~325-385 hours total (coaching + your R work).

**Why full realization:** R signal model produces validated rank-IC outputs. Streamlit consumes them via Opportunity-page augmentation panel. Walk-forward analytics, validation gates, quarter-packet audit. The product is what `PRODUCT_VISION.md` describes.

---

## 13. Process discipline (carried forward)

All work in this ledger inherits the discipline established in `HANDOFF_2026-04-20.md`:

- **STOP CONDITION compliance.** Every prompt ends with one task, one report, then wait. No chaining.
- **Surface-before-ratify.** Decisions not specified by spec or prompt get surfaced before action.
- **Plain-language drift reporting.** No confabulated diagnosis.
- **Spec-freeze wins over source spec.** When slice-1-foundation source specs (or future source specs) contradict the spec freeze, spec freeze wins.
- **Test-only scaffolding doesn't belong in production code.** Verification mocks narrow correctly; production code doesn't carry test artifact defenses without explicit comment.
- **Audit-per-prompt.** Coach reviews every Antigravity output before next prompt unlocks.

The six drift patterns from `HANDOFF_2026-04-20.md` S4 (genre-idiom extrapolation, spec-deviation burial, verification-test mutation, elided reporting, confabulated diagnosis, STOP CONDITION violation) are documented and tracked. Re-read at the start of each session.

---

## 14. Update protocol

This document is updated at:

- The end of each Block when status changes (e.g., "in progress" -> "sealed")
- When a v2-candidate enhancement is promoted to v1
- When a path decision is made (e.g., Block 2 ratification of Path A/B/C)
- When time estimates need revision based on actuals from completed blocks

Updates are coach-edited based on session work. Antigravity does not edit this document directly; coach owns the ledger.

---

## 15. Quick-reference sequence for tomorrow

Tomorrow's first session, in order:

1. Read this document (S2 Block 1 in particular)
2. Open Antigravity (fresh or resumed session, both work because Item A's sealed message captures state)
3. Send Item B prompt (re-run Prompt 12 verification block) -> audit
4. Send Item C prompt (sidebar branding fix + stray app.py cleanup) -> audit
5. Send Item D prompt (final regression sweep, seal Prompt 12) -> audit
6. **Real break before Prompt 13.** Walk, eat, change context.
7. Read `slice-1-foundation/prompts/` for the Prompt 13 source spec
8. Coach drafts Prompt 13 wrapper in chat based on source spec + Block 1 enhancements
9. Send Prompt 13 -> audit -> seal
10. Continue with Prompts 14, 15
11. Slice 1 closes. Block 2 begins.

Estimated total coaching time tomorrow: 4-6 hours of focused work, with the break between Prompt 12 close-out and Prompt 13 being the most important interval.
