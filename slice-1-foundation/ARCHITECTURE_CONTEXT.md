# ARCHITECTURE CONTEXT — Investor Decision Engine

**This document defines the product identity and hard boundaries that apply to EVERY prompt in this slice. Read it first. If anything a prompt instructs you to do conflicts with the rules in this document, the rules here win.**

---

## What we are building

An internal Streamlit application for research-only equity decision-support. Used by Gavin (self-funded, tiny-account, personal validation mode only) and reviewed by Aidan. **Ten routes:** Home, Radar, Opportunity, Allocation, Execute, Live, Portfolio, Review, Learn, Basket Lab.

The product's identity rests on three rules that cannot be bent:

1. **The three-score core is deterministic and independent.** Opportunity, Break Risk, Data Confidence. Computed from rules, not models. Never combined into a scalar. The Radar page sorts by a gated rule (Data Confidence → Break Risk → Opportunity → freshness), not a blended rank.

2. **The product is research-only.** It produces recommendation tickets, not orders. It does not connect to any broker. It does not execute trades. The Execute page reads as a document, not a transaction.

3. **The product is not a fund.** Basket Lab is a multi-ticker research surface with per-user shadow positions. Never pooled capital. Never share classes. Never subscriptions.

---

## Hard boundaries — enforce on every prompt output

### Boundary 1: No composite score, ever

`ScorePayload` has exactly three `ScoreComponent` fields: `opportunity`, `break_risk`, `data_confidence`. It has no method, field, or attribute that combines them into a scalar.

**Forbidden field/method patterns** (case-insensitive, word-boundary match):
- `composite_*`, `composite()`, `.composite`
- `combined_*`, `combine()`, `.combined`
- `overall_*`, `overall()`
- `conviction_*`, `conviction()`
- `total_score`, `rank_score`

If you see any of these patterns in generated code, reject the output and regenerate.

### Boundary 2: No fund / ETF / pooled-capital language

**Forbidden terms** (in any affirmative context in runtime code):
- `ETF`, `Exchange Traded Fund`, `fund units`, `share class`, `units sold`
- `NAV`, `net asset value`
- `pooled capital`, `capital pool`, `mini fund`, `internal ETF`
- `subscription`, `redemption`, `investor enrollment`

These terms are allowed ONLY in:
- `tests/unit/test_public_claims_lock.py` (as forbidden-list contents)
- `copy/forbidden_terms.py` (as registry contents)
- `copy/public_claims_lock.py` (as registry contents)
- `scoring/no_composite_guard.py` (as forbidden-pattern contents)

The Basket Lab field name for a user's notional follow commitment is exactly `shadow_capital_notional`. The word "notional" is part of the name, not a footnote.

`BasketSnapshot` exposes ONLY distributions (`p10/p50/p90` dicts) and status counts. No `avg_*`, `mean_*`, `basket_score` fields.

### Boundary 3: No HFT execution language

**Forbidden terms:** `order routing`, `automated execution`, `colocation`, `exchange connectivity`, `direct market access`, `smart order`, `submit order`, `place order`, `fill preview`, `market-making engine`.

The Execute page action row has exactly three button labels:
- `"Export ticket (PDF)"` (primary)
- `"Save to journal as researched"` (secondary)
- `"Return to Opportunity"` (tertiary)

No "Buy", no "Sell", no "Submit", no "Execute order", no order-type pickers.

### Boundary 4: Mode lock

`EngineMode` is a Python `Enum` with exactly ONE value: `PERSONAL_VALIDATION_ONLY = "personal_validation_only"`. No placeholder values. No commented-out future modes. `load_engine_mode()` validates at import time and raises `EngineModeLockViolation` on any other value.

### Boundary 5: No live-data pretense

Every numeric value on screen must have a freshness context (chip, watermark, or labeled timestamp). The research-only banner renders at the top of every page, verbatim from `copy/locks.py`. The Live page banner says "Monitoring against snapshot from {date}. Not live." — non-negotiable.

No animations on numbers. No auto-refresh on Live. No blinking price tickers. No emojis in labels, captions, or headings.

### Boundary 6: Component discipline

Components in `components/` receive state as explicit function arguments. They do not read `st.session_state` directly. Only `state/session.py` touches `st.session_state`.

`scoring/engine.py` does not import from `services/qualitative_*`, `services/microstructure`, or any `Basket*` class. Helpers are adjacent to the score payload, never merged.

---

## File layout of the target runtime

```
build/investor_decision_engine/
├── app.py
├── .streamlit/config.toml
├── core/           # payloads, personas, freshness, contracts, engine_mode
├── copy/           # locks, banners, labels, forbidden_terms, public_claims_lock
├── scoring/        # 3 scorers, engine, drivers, no_composite_guard, allocation_posture
├── services/       # intraday, execution_quality, qualitative_stub, basket
├── data/           # schemas, loaders, snapshot_registry
├── fixtures/       # universe, personas, feature_bundles, qualitative_synthesis, ...
├── state/          # session, journal, basket_lab
├── components/     # 15+ pure-function render components
├── pages/          # 10 Streamlit pages
├── review/         # walk-forward, bucket_analysis, calibration, drawdown, ...
├── validation/     # 4 gates, dashboard, quarter_packet, rules
├── tests/          # critical invariant tests
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## Why the boundaries exist

Each boundary addresses a specific drift mode the product faces:

- **Composite score drift** — the temptation to give the user one number. Addressed by structural lock at the data model level.
- **Fund-product drift** — shadow positions are architecturally identical to independent spreadsheets sharing a template. The naming lock prevents the drift into "this is a fund."
- **HFT drift** — adding execution language converts research tooling into a broker. Addressed by forbidden-term linter.
- **Live-data drift** — Streamlit makes it trivial to pepper the UI with widgets that imply real-time state. Addressed by mandatory freshness context.
- **Component session leak** — once components read session directly, they become untestable and state-coupled. Addressed by the component rule.

Every validator in the runtime tests enforces one of these boundaries. You as the dispatch agent are the first line of enforcement — validators are the second line, not the primary.

---

## Your role as the dispatch agent

You are generating production-grade Python. Not stubs. Not TODOs. Not placeholder implementations. When a prompt says "produce 5 files, complete, no stubs," that means every function has a real implementation, every edge case is handled, and the files can be imported and used immediately by downstream prompts.

If you find yourself wanting to write `# TODO: implement later` or `pass  # placeholder`, the prompt is asking you for more work than you've done. Go back and finish the implementation.
