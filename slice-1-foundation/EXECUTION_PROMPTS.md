# EXECUTION PROMPTS — Slice 1

These are the exact messages to paste into Claude Dispatch, in order. **One at a time.** Wait for each to complete before pasting the next.

## Prompt 0 — Orientation (send this first)

```
I've uploaded a dispatch slice package. Before we start building:

1. Unzip the package if you haven't already
2. Read ARCHITECTURE_CONTEXT.md in full — this defines the product identity and hard boundaries that apply to every subsequent prompt
3. Read BUILD_STATE.md to confirm what must exist before this slice (and verify if applicable)
4. Look at the structure of spec_context/ and prompts/ — these are your raw materials

Confirm:
- Package extracted and readable
- Architecture context understood, especially the 6 hard boundaries
- Build state verified (prior slice outputs present, or 'starting fresh' for Slice 1)
- Ready to receive the first execution prompt

Do not start building yet. Just confirm readiness. Wait for my next message.
```

**Expected response time:** 2-5 minutes.
**What to watch for:** dispatch should list the files it can see and confirm the 6 boundaries. If it starts trying to execute prompts, stop it and restate that this is orientation-only.

---

## Prompt 1 — FOUND-00-payloads

```
Execute the master prompt at prompts/00_foundation/00_payloads.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.4.3
- streamlit_plan.16
- streamlit_plan.31

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- core/__init__.py
- core/payloads.py
- core/personas.py
- core/freshness.py
- core/contracts.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 5
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 2 — FOUND-01-engine-mode

```
Execute the master prompt at prompts/00_foundation/01_engine_mode.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.46

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- core/engine_mode.py
- config/engine_mode.toml

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 2
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 3 — FOUND-02-copy-locks

```
Execute the master prompt at prompts/00_foundation/02_copy_locks.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.3.5
- streamlit_plan.49
- streamlit_plan.33
- dashboard_preview.2

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- copy/__init__.py
- copy/locks.py
- copy/banners.py
- copy/labels.py
- copy/public_claims_lock.py
- copy/forbidden_terms.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 6
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 4 — FIX-10-universe-personas

```
Execute the master prompt at prompts/10_fixtures/10_universe_and_personas.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.5.4
- streamlit_plan.8
- dashboard_preview.2

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- fixtures/universe.json
- fixtures/personas.json
- data/__init__.py
- data/schemas.py
- data/loaders.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 5
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 5 — FIX-11-feature-bundles

```
Execute the master prompt at prompts/10_fixtures/11_feature_bundles.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.5.3
- streamlit_plan.8.3

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- fixtures/market_snapshots/2026-04-15/feature_bundles/*.json
- fixtures/manifest.json

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 2
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 6 — SCORE-20-opportunity

```
Execute the master prompt at prompts/20_scoring/20_opportunity_scorer.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.5

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- scoring/__init__.py
- scoring/opportunity.py
- scoring/weights.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 3
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 7 — SCORE-21-break-risk

```
Execute the master prompt at prompts/20_scoring/21_break_risk_scorer.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.5

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- scoring/break_risk.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 1
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 8 — SCORE-22-data-confidence

```
Execute the master prompt at prompts/20_scoring/22_data_confidence_scorer.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.5

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- scoring/data_confidence.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 1
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 9 — SCORE-23-engine-drivers

```
Execute the master prompt at prompts/20_scoring/23_engine_and_drivers.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.5.1
- streamlit_plan.5.2
- streamlit_plan.12

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- scoring/engine.py
- scoring/drivers.py
- scoring/no_composite_guard.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 3
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 10 — STATE-30-session

```
Execute the master prompt at prompts/30_state/30_session.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.4

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- state/__init__.py
- state/session.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 2
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 11 — COMP-40-core-components

```
Execute the master prompt at prompts/40_components/40_core_components.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.4.7
- dashboard_preview.2
- dashboard_preview.10

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- components/__init__.py
- components/score_trio.py
- components/freshness_badge.py
- components/research_only_banner.py
- components/compliance_banner.py
- components/persona_selector.py
- components/provider_status_strip.py
- components/driver_list.py
- components/degraded_state.py
- components/empty_state.py
- components/fixture_watermark.py
- components/invalidation_chip.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 12
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 12 — SHELL-80-app-shell

```
Execute the master prompt at prompts/80_shell/80_app_shell.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.4.1
- streamlit_plan.4.6
- dashboard_preview.2

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- app.py
- .streamlit/config.toml

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 2
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 13 — PAGE-50-home

```
Execute the master prompt at prompts/50_pages/50_home.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.3.1
- dashboard_preview.3
- dashboard_preview.4.1

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- pages/1_Home.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 1
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 14 — PAGE-51-radar

```
Execute the master prompt at prompts/50_pages/51_radar.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.3.2
- dashboard_preview.4.2

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- pages/2_Radar.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 1
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---

## Prompt 15 — PAGE-52-opportunity

```
Execute the master prompt at prompts/50_pages/52_opportunity.md.

**Read the prompt body in full.** It contains the complete specification.

Referenced PDF sections (in spec_context/):
- streamlit_plan.3.3
- streamlit_plan.6
- dashboard_preview.4.3

**Produce these files under build/investor_decision_engine/**, complete, no stubs:
- pages/3_Opportunity.py
- components/qualitative_panel.py
- services/__init__.py
- services/qualitative_base.py
- services/qualitative_stub.py

**Hard boundaries (from ARCHITECTURE_CONTEXT.md) to enforce inline:**
1. ScorePayload has three independent components, no composite (forbidden: composite_, combined_, overall_, conviction_, total_score, rank_score)
2. No fund/ETF/pooled-capital language (ETF, fund, NAV, subscription, redemption, share class, units sold, pooled capital)
3. No HFT execution language (order routing, submit order, place order, smart order, colocation)
4. EngineMode has exactly one value: PERSONAL_VALIDATION_ONLY
5. Components do not read st.session_state directly (receive state as args)
6. Every dataclass frozen=True, use field(default_factory=...) for mutable defaults

**Success report format:**
- Files written: [list with line counts]
- Boundaries confirmed: [which of the 6 you verified, explicitly]
- Drift caught: [anything you had to reject and regenerate, or 'none']
- Notes for next prompt: [1-2 sentences, only if worth flagging]

**STOP CONDITION:** After writing the files and emitting the success report, STOP. Do not move to the next prompt. Wait for my next message.
```

**Expected time:** depends on file count; 10-25 min for most prompts.
**Files produced:** 5
**Watch for:** if the success report is missing the boundary check section, ask dispatch to re-emit in the exact format specified.

---



## Prompt FINAL — Placeholder pages (run last, ensures app navigates without errors)

```
Create placeholder pages for routes not yet built in this slice. These prevent 404s when a user clicks into an unbuilt sidebar route while we work through later slices.

**Produce these files**, each identical in structure (only the page title differs):

- `build/investor_decision_engine/pages/4_Allocation.py` — title: "Allocation"
- `build/investor_decision_engine/pages/5_Execute.py` — title: "Execute"
- `build/investor_decision_engine/pages/6_Live.py` — title: "Live"
- `build/investor_decision_engine/pages/7_Portfolio.py` — title: "Portfolio"
- `build/investor_decision_engine/pages/8_Review.py` — title: "Review"
- `build/investor_decision_engine/pages/9_Learn.py` — title: "Learn"
- `build/investor_decision_engine/pages/10_Basket_Lab.py` — title: "Basket Lab"

**Required content for each placeholder page:**

```python
"""Placeholder — comes online in Slice 2."""
from __future__ import annotations

import streamlit as st

from components.research_only_banner import render as render_research_only_banner
from components.compliance_banner import render as render_compliance_banner
from components.fixture_watermark import render as render_fixture_watermark
from copy.labels import PAGE_TITLES
from state.session import get_session


def main() -> None:
    render_research_only_banner()
    render_compliance_banner()

    st.title(PAGE_TITLES["<route_key>"])

    st.info(
        "This page is part of Slice 2 of the build. "
        "Coming in the next dispatch session."
    )

    st.markdown(
        """
        **What this page will do when built:**

        <one_paragraph_description_matching_streamlit_plan>

        Other pages in this app that are ready to explore:
        - Home
        - Radar
        - Opportunity
        <adjust_list_based_on_what_is_built>
        """
    )

    session = get_session()
    render_fixture_watermark(snapshot_id=session.snapshot_id)


main()
```

For each placeholder, fill in:
- `<route_key>` — the key matching `PAGE_TITLES` in `copy/labels.py` (e.g. "allocation", "execute", "live", etc.)
- `<one_paragraph_description_matching_streamlit_plan>` — 2-3 sentences describing what the page will do, drawn from the Streamlit plan PDF section for that route (§3.4 for Allocation, §3.5 for Execute, etc.). Do not invent behavior — use the plan's exact description.
- `<adjust_list_based_on_what_is_built>` — list only the routes that are ACTUALLY built and navigable in this slice. For Slice 1, the built-and-live routes are:
  - Home, Radar, Opportunity

**Hard boundaries (same as every prompt):**
- Research-only banner and compliance banner render on every placeholder
- No forbidden terms (ETF, fund, NAV, subscription, order routing, etc.)
- No fake content implying the feature works

**Success report format:**
- Files written: [list]
- Each placeholder renders both banners: YES
- Each placeholder uses locked PAGE_TITLES: YES

**STOP CONDITION:** After producing the placeholders and reporting, STOP. This is the final prompt in Slice 1. Tell me Slice 1 is complete and wait for my next message.
```

**Expected time:** 5-10 minutes (small, templated files).
**Watch for:** each placeholder must import the two banner components and render them. If any placeholder skips the banners, `tests/integration/test_banner_presence.py` (built in Slice 4) will fail later.

---

## Slice 1 complete — next steps

Once the placeholder prompt above has been completed:

1. The Streamlit app is now navigable end-to-end. Every sidebar route resolves to either a real page (built in this slice) or a clean placeholder.
2. If you have laptop access, you can run `streamlit run app.py` to walk through what you've built.
3. Move to **Slice 2**: upload `slice-2-*.zip` to a fresh dispatch session. Do not continue in this session — fresh context reduces drift risk.
