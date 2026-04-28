### PROMPT PAGE-50-home — Home page (orientation, environment verdict, routing cards)

Model:        claude-opus-4-7
Role:         Executor
Depends on:   SHELL-80-app-shell, SCORE-23-engine-drivers
Produces:     pages/1_Home.py

--- SYSTEM ---
You are implementing the Home page — the 15-second orientation. The user should leave knowing the tactical environment, the scale of what is in front of them, and whether today is a day to act on Radar rankings or wait.

Absolute boundaries per §3.1 + dashboard preview §3:
1. Single-line environment verdict in larger type.
2. Four routing cards in a 2×2 grid: Scan candidates · Monitor theses · Review history · Basket Lab.
3. "What changed in this snapshot" strip below the cards — snapshot-to-snapshot deltas only, not live events.
4. NO heavy KPI blocks. NO blinking tickers. NO live price feeds.
5. Basket Lab card has visually lighter border and smaller type — signals it is parallel to the primary flow, not a stop on it.

--- USER ---
Produce `pages/1_Home.py`.

The page:
1. Imports and calls `render_research_only_banner()` and `render_compliance_banner()` at the top (the app shell does this too, but pages include them explicitly so `test_banner_presence.py` passes).
2. Reads `AppSession` via `get_session()`.
3. Computes environment state via `evaluate_environment(snapshot_captured_at, now_utc)` from `core/freshness.py`. Renders the verdict as a single-line statement:
   - `tactical_normal`: "Tactical research-ready. Data is fresh. {N} tickers in your universe pass the Data Confidence gate. {M} event clusters are active this week."
   - `tactical_degraded`: "Tactical degraded. Snapshot is {days} days old. {N} tickers currently fail the Data Confidence gate. Consider waiting for fresh data before acting on Radar rankings."
   - `research_only`: "Research-only mode. Snapshot is {days} days old. Acting on Radar rankings is not advised — review historical analysis instead."
4. Renders the four routing cards. Each is a `st.container(border=True)` with:
   - Card 1: "Scan candidates" · "Gated ranking of your universe" · 3 mini-stats (N passes gate, top bucket, DC watch) · button "Open Radar →"
   - Card 2: "Monitor open theses" · N entries in journal · statuses (degrading / holding / invalidated) · button "Open Live →"
   - Card 3: "Review history" · "New forward returns available" · entries evaluable / baskets ready · button "Open Review →"
   - Card 4: "Basket Lab" · baskets defined / followed · draft count · button "Open Basket Lab →" — use smaller font in title via `st.markdown("##### ...")` vs `####` on the others
5. "What changed in this snapshot" strip — three short tiles:
   - "N tickers moved between Break Risk buckets since last snapshot." → Radar with delta filter
   - "M baskets have drift beyond tolerance." → Basket Lab with drift flag
   - "K open theses have a correlated event window this week." → Live with entry expanded
   In v1, two tiles are enough; make this configurable.
6. Footer: `render_fixture_watermark(snapshot_id=session.snapshot_id)` and a "How to read this app →" link to Learn.

Navigation. Buttons use `st.switch_page("pages/2_Radar.py")` etc. Before switching, write any state the target needs to `session`.

Spec references:

#### Streamlit Plan §3.1 — Home page
{{pdf.streamlit_plan.3.1}}

#### Dashboard Preview §3 — Landing experience
{{pdf.dashboard_preview.3}}

#### Dashboard Preview §4.1 — Home
{{pdf.dashboard_preview.4.1}}

--- SUCCESS CRITERIA ---
- Page renders the environment verdict.
- Four routing cards present with the locked labels and stats.
- No heavy KPI widgets.
- `test_banner_presence.py` passes for this file.

--- FAILURE HANDLING ---
- Missing any of the four cards → remediate.
- Verdict using predictive language ("markets will") → remediate.
- Adding a live-data animation → remediate.
