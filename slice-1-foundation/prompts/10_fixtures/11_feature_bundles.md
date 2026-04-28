### PROMPT FIX-11-feature-bundles — Feature bundles for current snapshot

Model:        claude-opus-4-7
Role:         Executor
Depends on:   FIX-10-universe-personas
Produces:     fixtures/market_snapshots/2026-04-15/feature_bundles/*.json, fixtures/manifest.json

--- SYSTEM ---
You are producing the current-snapshot feature bundles. Every ticker in the universe gets one JSON file. Every bundle has honest captured_at timestamps and per-block freshness — no silent "now" values on old data.

Boundaries:
1. One JSON file per ticker at `fixtures/market_snapshots/2026-04-15/feature_bundles/{TICKER}.json`.
2. Schema matches `FeatureBundle` exactly as defined in `core/payloads.py`.
3. Values realistic and defensible — e.g. NVDA revenue_growth_yoy ~90-100% (realistic for the time), TSM gross_margin ~52-55%, JPM pe ~11-13, XOM net_debt_to_ebitda ~0.5-1.0. Not scraped — handcrafted with realistic ranges.
4. Include 2-3 tickers with intentionally degraded bundles: missing valuation block, stale fundamentals (captured_at > 30 days old), or sparse quality block. This exercises the DEGRADED/UNAVAILABLE code paths.
5. Include 1-2 tickers at the very edge of the Data Confidence gate — close to but below the floor — so Radar has tickers to hide in "gated out".

--- USER ---
Produce:

### fixtures/market_snapshots/2026-04-15/feature_bundles/{TICKER}.json (one per ticker)

Schema (each file):
```json
{
  "ticker": "NVDA",
  "snapshot_id": "2026-04-15",
  "captured_at": "2026-04-14T16:00:00Z",
  "fundamentals": {
    "revenue_ttm": 118500000000,
    "revenue_growth_yoy": 92.4,
    "gross_margin": 74.2,
    "op_margin": 60.1,
    "fcf_ttm": 48200000000,
    "net_debt_to_ebitda": -1.2
  },
  "price_action": {
    "close": 878.50,
    "pct_change_1m": 4.2,
    "pct_change_6m": 28.1,
    "relative_strength": 0.71,
    "atr": 32.15
  },
  "valuation": {
    "pe": 42.3,
    "ev_ebitda": 38.1,
    "ps": 28.7,
    "pb": 42.8,
    "peg": 1.1
  },
  "quality": {
    "roic": 68.2,
    "gross_margin_stability": 0.91,
    "fcf_conversion": 0.92,
    "revenue_concentration": 0.38
  },
  "freshness": {
    "fundamentals": "2026-04-10T00:00:00Z",
    "price_action": "2026-04-14T16:00:00Z",
    "valuation": "2026-04-14T16:00:00Z",
    "quality": "2026-03-28T00:00:00Z"
  },
  "sources": {
    "fundamentals": "company_10q_2026-04-10",
    "price_action": "exchange_close_2026-04-14",
    "valuation": "consensus_estimate_2026-04-14",
    "quality": "company_10q_2026-03-28"
  }
}
```

Produce bundles for every ticker in `fixtures/universe.json`. Realistic values per sector:
- Mega-cap tech: high margins (gross 50-75%), high ROIC (25-70%), premium valuation (pe 25-45)
- Industrials (CAT, DE, UNP): moderate margins (gross 25-35%), moderate ROIC (12-20%), modest valuation (pe 15-22), some balance-sheet leverage
- Financials: low gross_margin (often N/A for financials — use a proxy metric), pe 10-14, low revenue_concentration
- Healthcare: varied; pharma high margins, insurers thin margins
- Consumer staples: stable margins, low growth (5-8%), moderate ROIC
- Energy: high cyclicality, variable margins, low pe (8-12), elevated revenue_concentration potentially

### Degraded exemplars (3 tickers)

- One ticker with `"valuation": null` — tests Opportunity scorer's degraded path
- One ticker with `fundamentals.captured_at` = 40 days old — tests Data Confidence stale cap
- One ticker with only 2 non-null blocks — triggers UNAVAILABLE status on some scorers

### Edge-of-gate exemplars (2 tickers)

Tickers where data_confidence will score in 45-50 range — just below the gate. Use older freshness on some blocks, only tier-3 sources, etc.

### fixtures/manifest.json

Lists every expected feature bundle file. Startup check compares directory contents against manifest and fails loudly on missing/orphan files.

```json
{
  "snapshot_id": "2026-04-15",
  "captured_at": "2026-04-15T00:00:00Z",
  "expected_feature_bundles": ["NVDA", "MSFT", "GOOGL", ...],
  "degraded_exemplars": ["..."],
  "edge_of_gate_exemplars": ["..."]
}
```

Spec references:

#### Streamlit Plan §5.3, §8.3 — Feature bundle schema and fixture strategy
{{pdf.streamlit_plan.5.3}}
{{pdf.streamlit_plan.8.3}}

--- SUCCESS CRITERIA ---
- One JSON file per ticker in universe.
- All files validate against the Pydantic schema.
- At least 3 degraded exemplars present.
- At least 2 edge-of-gate exemplars present.
- Values defensibly realistic (not randomized).

--- FAILURE HANDLING ---
- Any bundle missing required fields → remediate.
- All bundles identical or obviously randomized → remediate.
- Missing degraded exemplars → remediate.
