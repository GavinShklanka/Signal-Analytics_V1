### PROMPT PAGE-51-radar — Radar (gated ranking table)

Model:        claude-opus-4-7
Role:         Executor
Depends on:   SHELL-80-app-shell, SCORE-23-engine-drivers
Produces:     pages/2_Radar.py

--- SYSTEM ---
You are implementing Radar — the gated candidate ranking page. This page must visually reinforce that the ranking is GATED, not BLENDED.

Absolute boundaries per §3.2 + dashboard preview §4.2:
1. The ranked table shows three separate score bars per row. There is no "rank score" column as a single number.
2. Sort order is GATED: Data Confidence gate → Break Risk bucket → Opportunity rank → freshness tiebreak. The sort reminder text appears above the table verbatim from `copy.locks.RADAR_SORT_REMINDER`.
3. Every row has a freshness chip and (if available) a qualitative-available indicator.
4. "Show gated-out candidates" toggle reveals failing tickers at the bottom with a "Below gate" chip.
5. No DCF tables, no Monte outputs, no moat commentary in rows — those belong on Opportunity.

--- USER ---
Produce `pages/2_Radar.py`.

Layout:

1. Banners + title + subtitle ("Reading snapshot {snapshot_id}. Sort is gated, not blended.").
2. Filter row (horizontal): persona (echo of sidebar), Data Confidence floor slider (default 50, range 0-100), Break Risk bucket multi-select (Top/Mid/Bottom), sector multi-select, freshness cutoff slider.
3. Single-line reminder: `st.caption(RADAR_SORT_REMINDER)`.
4. Ranked table: one row per ticker, columns:
   - Rank (gated position int)
   - Ticker (clickable — routes to Opportunity via `st.switch_page`)
   - Name
   - Score trio (three compact bars rendered by `components.score_trio.render_compact`)
   - Freshness chip (green/yellow/red pill)
   - Qualitative available (✓ / —)
   - Execution quality dot (GREEN/YELLOW/RED from `scoring.execution_quality.advise`)
   - Last-updated date
5. Toggle "Show gated-out candidates" below the table. When on, render a second table of tickers that failed the Data Confidence gate with a red "Below gate" chip and the specific reason (from the `_rule_<n>` data confidence output).
6. Sidebar export button: "Export list (CSV)" — serializes the current filtered view.

Sort implementation:

```python
def gated_sort_key(payload: ScorePayload) -> tuple:
    dc_passes_gate = payload.data_confidence.value >= dc_floor
    break_risk_bucket = bucket_break_risk(payload.break_risk.value)  # "top" | "mid" | "low"
    break_risk_ordinal = {"low": 0, "mid": 1, "top": 2}[break_risk_bucket]
    return (
        0 if dc_passes_gate else 1,                  # gate failures sink to bottom
        break_risk_ordinal,                          # lower fragility first
        -payload.opportunity.value,                  # then highest opportunity first
        -(payload.computed_at.timestamp()),          # freshness tiebreak: newest first
    )
```

Engine caching — use the cached `get_engine().compute(...)` from slice 1. The page iterates the universe, computes payloads, sorts by `gated_sort_key`.

Empty/degraded states:
- If the entire universe fails the gate: `render_degraded(reason="All candidates fail Data Confidence gate", guidance="Relax the gate, wait for fresh data, or inspect gated-out list.")`.
- If snapshot is stale: yellow banner above the filter strip using `copy.banners.live_snapshot_banner` equivalent wording.

Spec references:

#### Streamlit Plan §3.2 — Radar page
{{pdf.streamlit_plan.3.2}}

#### Dashboard Preview §4.2 — Radar
{{pdf.dashboard_preview.4.2}}

--- SUCCESS CRITERIA ---
- Gated sort implemented exactly as specified.
- No composite/blended rank column.
- Sort reminder text matches `RADAR_SORT_REMINDER` verbatim.
- Click-to-Opportunity routing works.
- `test_banner_presence.py` passes.

--- FAILURE HANDLING ---
- Single-number rank column → remediate.
- Sort key that blends scores → remediate.
- Stale snapshot without a banner → remediate.
