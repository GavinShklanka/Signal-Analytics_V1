### PROMPT COMP-40-core-components — Reusable UI components

Model:        claude-opus-4-7
Role:         Executor
Depends on:   FOUND-00-payloads, FOUND-02-copy-locks, STATE-30-session
Produces:     components/__init__.py, components/score_trio.py, components/freshness_badge.py, components/research_only_banner.py, components/compliance_banner.py, components/persona_selector.py, components/provider_status_strip.py, components/driver_list.py, components/degraded_state.py, components/empty_state.py, components/fixture_watermark.py, components/invalidation_chip.py

--- SYSTEM ---
You are producing the reusable UI component library. Every component is a pure function: takes typed args, renders Streamlit output, returns nothing. NO component reads `st.session_state` directly.

Boundaries per §4.7:
1. Every component receives its data as an explicit argument. No implicit session access inside components.
2. `FreshnessMeta` is a required arg wherever a number is displayed. A value without freshness context is not rendered.
3. Components are visually muted, research-tool aesthetic. No emojis. No animation. No color beyond the locked palette.

--- USER ---
Produce all twelve components.

### components/score_trio.py

Two render functions — `render_compact(payload: ScorePayload)` and `render_full(payload: ScorePayload)`.

`render_compact` (used in Radar rows and Basket Lab constituents): three tiny stacked bars side-by-side, each labeled with its numeric score. Color-coded per-score thresholds. Returns nothing.

`render_full` (used on Opportunity): three large semi-circular gauges in three columns, each with:
- Numeric score centered (e.g. "72")
- Score label ("Opportunity Score", "Break Risk Score", "Data Confidence Score")
- Color-coded arc segments
- Status chip if DEGRADED or UNAVAILABLE

When a score has `status=UNAVAILABLE`, render a grayed gauge with "Unavailable" in the center and a small red note below naming missing features.

Implementation tip: since Streamlit doesn't have native gauges, use a small custom visual built from a horizontal progress-bar or an HTML block with `st.markdown(..., unsafe_allow_html=True)`. Keep the HTML minimal.

### components/freshness_badge.py

`render(meta: FreshnessMeta)` — small colored pill:
- Green "Fresh · {age}" if age < 2 days
- Yellow "Stale · {age}" if 2-7 days
- Red "Unavailable" if > 7 days or missing

Age formatted as "{N}h" or "{N}d" or "{N}w".

### components/research_only_banner.py

`render()` — one function, reads `copy.locks.RESEARCH_ONLY_BANNER` and renders a dark-navy banner across the top of the page. Uses `st.markdown` with inline style.

### components/compliance_banner.py

`render()` — renders the two-line compliance stack:
- Line 1: `RESEARCH_ONLY_BANNER`
- Line 2: `COMPLIANCE_BANNER_SECOND_LINE`

### components/persona_selector.py

`render(current: str) -> str` — sidebar `selectbox` bound to persona IDs. Writes the selection back to the session. Caption below: "Adjusts score weights. Does not change raw facts."

### components/provider_status_strip.py

`render(status: ProviderStatus, snapshot_id: str, captured_at: datetime)` — top-right of header:
- Green dot + "Snapshot {date} · Systems OK" if health == ok
- Yellow dot + "Snapshot {date} · Stale data" if health == degraded
- Red dot + "Snapshot {date} · Degraded" if health == unavailable

### components/driver_list.py

`render(drivers: list[Driver], title: str, max_count: int = 3)` — renders a short list with driver name and weight contribution. Positive weights in green text, negative in red. Small type.

### components/degraded_state.py

`render(reason: str, guidance: str)` — renders a designed degraded-state block:
- Icon-style indicator (plain character, no emoji)
- Heading: the reason
- Body: the guidance
- Border container, neutral muted background

### components/empty_state.py

`render(title: str, subtitle: str, primary_action_label: str | None = None, primary_action_callback=None)` — first-run or empty-filter block.

### components/fixture_watermark.py

`render(snapshot_id: str)` — footer strip on every page: "Reading snapshot {snapshot_id}. Fixture-backed. v0.7.0-internal" in small gray type.

### components/invalidation_chip.py

`render(payload: ScorePayload)` — extracts the invalidation logic from payload drivers and renders a chip: "Thesis invalidates if …". If no invalidation is derivable, renders "Invalidation level pending — review Break Risk drivers."

### components/__init__.py

Re-export all the render functions with clear aliases:
```python
from .score_trio import render_compact as score_trio_compact, render_full as score_trio_full
from .freshness_badge import render as freshness_badge
# etc.
```

This lets pages import cleanly: `from components import score_trio_full, freshness_badge, ...`.

### IMPORTANT RULES

- NO component reads `st.session_state`. Everything comes in as arg.
- NO component imports from `pages/`.
- NO component does business logic — only rendering. Business logic lives in scoring/, state/, services/.
- NO emoji in labels, captions, or headings.

Spec references:

#### Streamlit Plan §4.7 — Reusable components
{{pdf.streamlit_plan.4.7}}

#### Dashboard Preview §2 — Dashboard shell
{{pdf.dashboard_preview.2}}

#### Dashboard Preview §10 — Visual priorities
{{pdf.dashboard_preview.10}}

--- SUCCESS CRITERIA ---
- Twelve components, each a pure render function.
- No `st.session_state` access inside components.
- FreshnessMeta required wherever numeric values are displayed.
- No emojis.
- Score trio has compact and full variants.

--- FAILURE HANDLING ---
- Session access inside a component → remediate.
- Score trio as a single number → remediate.
- Emoji in any component → remediate.
