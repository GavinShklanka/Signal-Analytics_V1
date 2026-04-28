# Signal Analytics

Personal-research analyst workbench. A Streamlit application for gated-not-blended equity ranking with persona-aware scoring, built under Black Point Analytics for internal validation use. Research-only — not for-sale, not registered as a financial advisor, not a trading interface.

This repository contains the runtime code, synthetic fixtures, and the seven canonical specification documents that govern the build.

---

## Status

Slice 1 in progress. Home page and Radar page complete and rendering. Opportunity page (ticker detail view) under active development.

| Page | Status |
|---|---|
| Home — orientation and routing | Complete |
| Radar — gated ranking table | Complete |
| Opportunity — ticker detail | In progress |
| Allocation, Execute, Live, Portfolio, Review, Learn | Placeholders (Slice 2+) |
| Basket Lab | Placeholder (Block 6) |

---

## Prerequisites

- Python 3.11 or later (built and tested on 3.13.5)
- pip (comes with Python)
- About 50 MB of free disk space
- A modern browser (Streamlit opens its UI in your default browser)

No GPU required. No external API keys required for Slice 1 — the build runs against synthetic fixtures by design.

---

## Quick start

Clone the repo, install dependencies, run Streamlit:

```bash
git clone https://github.com/GavinShklanka/Signal-Analytics_V1.git
cd Signal-Analytics_V1/build/investor_decision_engine
pip install -r requirements.txt
streamlit run app.py
```

Streamlit opens a browser tab at http://localhost:8501. Navigate via the sidebar.

---

## Suggested click-through

To see what's actually built:

1. **Home** — read the verdict, look at the four routing cards, note the dashed border on the Basket Lab card (parallel-flow visual treatment)
2. **Radar** — try the filters, especially the Data Confidence floor slider; toggle "Show gated-out candidates" to see the second table at reduced opacity with red "Below gate" chips and the specific DC reason
3. **Sidebar** — switch personas (Tactical / Compounder / Neutral) and watch the Radar ranking re-sort
4. **Sidebar → Export filtered list (CSV)** — downloads a CSV of the current filtered Radar view

Other pages are placeholders that render banners, a heading, and a "Coming in a future implementation prompt" message. Not broken — not yet built.

---

## Architecture

This codebase is governed by seven canonical specification documents, all at the repository root. Read in this order if onboarding to the codebase:

1. **`README.md`** (this file) — repo-facing quick start
2. **`README_SPEC_FREEZE.md`** — full architecture, 7-layer stack, 14 invariants, regulatory posture
3. **`PRODUCT_VISION.md`** — product identity, primary user workflow, data stack, quantitative toolkit specification, six-phase timeline (5,057 words)
4. **`MODEL_SPEC.md`** — LLM layer specification: Llama 3.1 8B Instruct primary, AWQ 4-bit quantization, Together AI hosted, RAG over SEC EDGAR + Obsidian via Khoj, $75/month auto-cutoff (4,507 words)
5. **`SIGNAL_MODEL_SPEC.md`** — quantitative R signal model, Path C hybrid architecture (R writes parquet, Streamlit reads, never merged with rules-based scorer), augment-not-replace ratification (4,346 words)
6. **`DESIGN_SYSTEM.md`** — typography, color palette, components, anti-patterns, CSS injection delivery (3,604 words)
7. **`HANDOFF_2026-04-20.md`** — six drift patterns cataloged, comprehension protocol, build discipline framework (3,359 words)
8. **`BUILD_LEDGER.md`** — work backlog, Blocks 1-9, ratified enhancements, v2-flagged candidates (4,035 words)

Plus the Slice 1 source specs at `slice-1-foundation/prompts/` which govern individual prompt-level work.

---

## What "gated, not blended" means

The architecture defining choice. Tickers are scored on three independent dimensions:

- **Opportunity** — higher value means better opportunity
- **Break Risk** — higher value means more fragile (inverse convention)
- **Data Confidence** — higher value means more reliable underlying data

These three scores are **never combined into a composite score**. The Radar page sorts by:

1. Data Confidence gate (gate-failing tickers sink to bottom)
2. Break Risk bucket (low fragility first, then mid, then top)
3. Opportunity score (descending)
4. Computed-at timestamp (newest first, freshness tiebreak)

You see three separate score bars per row. Tickers are ranked within bands, not summed across them. The Radar UI surfaces this via the "Sort: Data Confidence gate → Break Risk bucket → Opportunity rank → freshness tiebreak" reminder above every ranking table.

This is what the regulatory posture demands and what differentiates Signal Analytics from a typical equity-screener.

---

## Compliance posture

Reading 3 ratified by counsel review (2026-04-20):

- Professional-grade for personal use, NOT for-sale
- Not registered under Canadian provincial securities legislation
- Not registered under National Instruments 31-103, 41-101, 81-102, or 81-105
- Banner copy is locked: "Research-only decision-support. Not an order. Not a trade. Not a broker."
- User-facing strings forbid: Buy / Sell / Trade / Order / Submit / Brokerage
- The clickable ticker action throughout the app is "view ticker on Opportunity," never "buy ticker"

The compliance banners render at the top of every page, sourced from the locked text constants in `text_locks/locks.py`.

---

## Roadmap (post Slice 1)

**Block 2** — product-scoping conversation, no code

**Block 3** — real-data ingestion. Alpaca primary, yfinance fallback, provider abstraction layer, trading endpoint guard, historical backfill capability. Replaces the synthetic fixtures.

**Block 4** — quantitative toolkit. OLS with White standard errors, three- and five-factor DuPont decomposition, GBM with bootstrap Monte Carlo. Plus ratified enhancements: Fama-French factor attribution, valuation triangulation panel.

**Block 5** — qualitative LLM layer per `MODEL_SPEC.md`. Llama 3.1 8B Instruct primary, AWQ 4-bit quantization, Together AI hosted, RAG over SEC EDGAR + Obsidian via Khoj, $75/month auto-cutoff (4,507 words)

**Block 6** — basket construction with PDF export, plus rebalance tool with print-friendly trade list.

**Block 7** — backtest, walk-forward, calibration.

**Block 8** — validation gates and quarter packet.

**Block 9** — R signal model parallel track per `SIGNAL_MODEL_SPEC.md`.

The full breakdown including hour estimates and sub-task lists lives in `BUILD_LEDGER.md`.

---

## Contact

Gavin Shklanka — gavin.shk07@gmail.com  
GitHub: [github.com/GavinShklanka](https://github.com/GavinShklanka)  
LinkedIn: [linkedin.com/in/gavinshklanka07](https://linkedin.com/in/gavinshklanka07)
