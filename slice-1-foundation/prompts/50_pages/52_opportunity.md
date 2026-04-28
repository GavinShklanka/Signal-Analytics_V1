### PROMPT PAGE-52-opportunity — Opportunity page (the analyst workspace)

Model:        claude-opus-4-7
Role:         Executor
Depends on:   SHELL-80-app-shell, SCORE-23-engine-drivers
Produces:     pages/3_Opportunity.py, components/qualitative_panel.py, services/__init__.py, services/qualitative_base.py, services/qualitative_stub.py

--- SYSTEM ---
You are implementing the Opportunity page — the page where a ticker stops being a row and becomes a thesis. This is the most visually and logically complex page in the product. The architectural hierarchy from §3.3 is non-negotiable:

1. Deterministic core block — ALWAYS on top, ALWAYS largest visual weight.
2. Persona suitability panel.
3. Member-of-baskets strip (if applicable).
4. Qualitative overlay — subordinate container, visually distinct, collapsible.
5. Intraday tactical context panel.
6. Execution quality advisory inline note.
7. Microstructure overlay (v1 renders unavailable state).
8. Action row.

Absolute boundaries:

1. **Scores render before the overlay service is even called.** If qualitative synthesis fetch throws, scores still render. Wrap the overlay call in a try/except. Never let overlay failure suppress scores.
2. **The page reads payloads from `ScoreEngine.compute()` via `@st.cache_data`-wrapped function.** It does not recompute on every rerun.
3. **Degraded states are designed UI.** When Data Confidence is below threshold, the "what makes this attractive" block is replaced — not hidden — with a specific message ("Insufficient Data Confidence to support thesis narrative. Improve inputs or wait.").
4. **No emojis on numbers or scores.** Plain type. No animated counters. No confetti.
5. **Action row uses locked copy labels.** Primary = "Move to Allocation →", secondary = "Add to journal", tertiary = "Mark for review". No "Buy", no "Submit", no "Execute".

--- USER ---
Produce the page, the qualitative panel component, and the stub qualitative service.

### services/qualitative_base.py

```python
"""Qualitative overlay interface.

v1.0 scope is bounded per streamlit_plan.pdf §6:
  - Persona normalization (stub).
  - Company-source synthesis (pre-baked for 8 curated tickers).
  - Bounded explanation (fixed schema, no free text blobs).

NOT in v1.0:
  - External narrative contrast.
  - Moat / durability interpretation.
  - Contradiction handling.
  - Live LLM inference.
"""
from __future__ import annotations

from typing import Protocol
from core.contracts import QualitativeSynthesis, OverlayUnavailable
from core.personas import Persona


class CompanySourceBundle(Protocol):
    ticker: str
    snapshot_id: str
    raw_materials: dict[str, str]  # source_key -> text excerpt


class IQualitativeOverlay(Protocol):
    def synthesize(
        self,
        ticker: str,
        company_sources: CompanySourceBundle | None,
        persona: Persona,
    ) -> QualitativeSynthesis | OverlayUnavailable: ...
```

### services/qualitative_stub.py

```python
"""Stub qualitative overlay backed by pre-baked synthesis fixtures.

For v1.0:
  - Returns QualitativeSynthesis for tickers in fixtures/qualitative_synthesis/.
  - Returns OverlayUnavailable for all other tickers.
  - generated_by = "fixture:v1" on every returned synthesis.

In v1.1, services/qualitative_mistral.py replaces this behind the same interface.
"""
```

Implement `StubQualitativeOverlay`:
- Constructor reads all JSON files in `fixtures/qualitative_synthesis/` into a dict keyed by ticker.
- `synthesize(ticker, company_sources, persona)` returns the fixture if available, else `OverlayUnavailable`.
- Cache the index at construction time. A refresh method `reload()` is available for dev.
- Every returned `QualitativeSynthesis` has `bounded_warning = QUALITATIVE_BOUNDED_WARNING` from copy/locks.py.

### components/qualitative_panel.py

Pure component. Signature:

```python
def render(ticker: str, synthesis: QualitativeSynthesis | OverlayUnavailable) -> None:
    """Renders the bounded qualitative overlay container.

    Layout:
      - Slightly darker container background.
      - Title row: "Qualitative overlay · company-source synthesis (bounded, experimental)".
      - If OverlayUnavailable: single line "Qualitative overlay unavailable for this ticker. Deterministic scores above are complete without it." (copy from locks.py).
      - If QualitativeSynthesis: four sub-sections, each 2-3 sentences:
          1. What the company sells
          2. Claimed edge
          3. Strategic direction signals
          4. Recent disclosures summary
      - Footer: small gray text = bounded_warning from synthesis.
      - Source list with citations.
      - Collapsible (use st.expander defaulted to open).

    Never raises. Never mutates session state. Never produces synthetic text not in the fixture.
    """
```

Use `st.container(border=True)` for visual subordination. Do NOT use emojis or icons. Use `st.caption()` for the bounded warning.

### pages/3_Opportunity.py

Page structure:

```python
"""Opportunity — analyst workspace.

The deterministic core is visually primary. Every other block subordinates to it.
"""
from __future__ import annotations

import streamlit as st

from components.research_only_banner import render as render_banner
from components.compliance_banner import render as render_compliance
from components.persona_selector import render as render_persona_selector
from components.score_trio import render_full as render_score_trio_full
from components.driver_list import render as render_drivers
from components.freshness_badge import render as render_freshness
from components.degraded_state import render as render_degraded
from components.invalidation_chip import render as render_invalidation
from components.fixture_watermark import render as render_watermark
from components.qualitative_panel import render as render_qualitative
from components.intraday_context_panel import render as render_intraday
from components.execution_quality_advisory_block import render as render_advisory_inline

from copy.labels import PAGE_TITLES, SECTION_LABELS
from copy.locks import (
    RESEARCH_ONLY_BANNER, EXECUTE_SUBTITLE, QUALITATIVE_UNAVAILABLE,
    MICROSTRUCTURE_UNAVAILABLE_V1,
)

from core.engine_mode import CURRENT_ENGINE_MODE
from scoring.engine import get_engine
from scoring.no_composite_guard import run_guard
from services.qualitative_stub import StubQualitativeOverlay
from services.intraday import get_intraday_context
from scoring.execution_quality import advise as advise_execution_quality
from state.session import get_session


def main() -> None:
    # Global chrome
    render_banner()
    render_compliance()

    session = get_session()
    render_persona_selector(current=session.persona_id)

    # Resolve the current ticker
    ticker = session.current_ticker
    if ticker is None:
        st.info("Pick a ticker from Radar to open its Opportunity page.")
        return

    st.title(PAGE_TITLES["opportunity"])
    st.caption(f"Snapshot: {session.snapshot_id}")

    # Compute score payload (cached)
    engine = get_engine()
    payload = engine.compute(ticker=ticker, persona_id=session.persona_id, snapshot_id=session.snapshot_id)

    # ---- Block 1: Deterministic core ----
    with st.container():
        st.subheader(SECTION_LABELS["deterministic_core"])
        render_score_trio_full(payload)  # three large gauges
        # Drivers row below each gauge
        cols = st.columns(3)
        with cols[0]:
            render_drivers(payload.opportunity.drivers, title="Opportunity drivers")
        with cols[1]:
            render_drivers(payload.break_risk.drivers, title="Break Risk drivers")
        with cols[2]:
            render_drivers(payload.data_confidence.drivers, title="Data Confidence drivers")
        render_invalidation(payload)

    # ---- Block 2: Persona suitability ----
    with st.container():
        _render_persona_suitability(payload, session.persona_id)

    # ---- Block 3: Member of baskets (if any) ----
    # (Lazy import to avoid cycles if basket module not present)
    try:
        from services.basket import memberships_for
        memberships = memberships_for(ticker=ticker, user_id=session.user_id)
        if memberships:
            _render_basket_memberships(memberships)
    except ImportError:
        pass  # basket module not in this slice

    # ---- Block 4: Qualitative overlay (bounded) ----
    overlay = StubQualitativeOverlay()
    try:
        synthesis = overlay.synthesize(ticker=ticker, company_sources=None, persona=get_session().persona)
    except Exception as exc:  # overlay failure never suppresses scores
        st.warning("Qualitative overlay service error — deterministic scores above are complete without it.")
        synthesis = None
    if synthesis is not None:
        render_qualitative(ticker=ticker, synthesis=synthesis)

    # ---- Block 5: Intraday tactical context ----
    intraday = get_intraday_context(ticker=ticker, snapshot_id=session.snapshot_id)
    render_intraday(intraday)

    # ---- Block 6: Execution quality advisory ----
    advisory = advise_execution_quality(ticker=ticker, snapshot_id=session.snapshot_id)
    render_advisory_inline(advisory)

    # ---- Block 7: Microstructure overlay (v1 unavailable) ----
    with st.container():
        st.caption(MICROSTRUCTURE_UNAVAILABLE_V1)

    # ---- Action row ----
    _render_action_row(ticker=ticker)

    render_watermark(snapshot_id=session.snapshot_id)


def _render_persona_suitability(payload: ScorePayload, persona_id: str) -> None:
    """Rules-based persona suitability paragraph. Not model-generated.

    Rule: tactical-first personas suit setups with high Opportunity and top-bucket-avoided
    Break Risk; long-term compounders suit setups with steady Break Risk and high Data Confidence.
    """
    ...


def _render_action_row(ticker: str) -> None:
    cols = st.columns([1, 1, 1])
    with cols[0]:
        if st.button("Move to Allocation →", use_container_width=True, type="primary"):
            st.session_state["__nav_to"] = "Allocation"
            st.rerun()
    with cols[1]:
        if st.button("Add to journal", use_container_width=True):
            # open journal form drawer
            st.session_state["__show_journal_form"] = True
    with cols[2]:
        if st.button("Mark for review", use_container_width=True):
            ...


def _render_basket_memberships(memberships: list) -> None:
    ...


if __name__ == "__main__" or True:  # Streamlit imports pages as modules
    main()
```

Implementation notes:

- The full file must be syntactically valid Python that Streamlit can load. Replace `...` placeholders in helper functions with real, minimal implementations.
- The persona suitability paragraph uses the rules I described above: emit 1-2 sentences based on score shape.
- The basket memberships block renders a `st.info()` strip listing each basket + role + target weight (render only if `services.basket.memberships_for` is importable and returns non-empty).
- Use `from __future__ import annotations` and explicit type imports for TYPE_CHECKING where the cost is meaningful.
- DO NOT pass `ScorePayload` through component args implicitly via session state. Always pass as explicit arg.

### Degraded state handling

Wrap the score trio render in logic:
- If `payload.data_confidence.value < 50`: add a prominent notice below the trio explaining attractiveness narrative is suppressed.
- If `payload.opportunity.status == UNAVAILABLE`: render the Opportunity gauge with "Unavailable" in gray, with a red note below naming the missing features. Other two gauges render normally.

Spec references:

#### Streamlit Plan §3.3 — Opportunity page
{{pdf.streamlit_plan.3.3}}

#### Streamlit Plan §6 — Qualitative overlay integration
{{pdf.streamlit_plan.6}}

#### Dashboard Preview §4.3 — Opportunity visual walkthrough
{{pdf.dashboard_preview.4.3}}

--- SUCCESS CRITERIA ---
- Page loads for a sample ticker without exception.
- Deterministic core renders above every other block.
- Qualitative panel renders in its bounded container; unavailable state is clean.
- Action row uses locked labels.
- No forbidden terms.
- No direct `st.session_state` access inside any component imported.

--- FAILURE HANDLING ---
- Overlay ordering violated (overlay above scores) → remediate.
- Action row labels include "Buy" / "Submit" / "Execute" → remediate.
- Page crashes when overlay service raises → remediate.
