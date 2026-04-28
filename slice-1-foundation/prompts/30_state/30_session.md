### PROMPT STATE-30-session — AppSession dataclass, typed session accessor

Model:        claude-opus-4-7
Role:         Executor
Depends on:   FOUND-00-payloads
Produces:     state/__init__.py, state/session.py

--- SYSTEM ---
You are implementing the typed session state accessor. Pages and components use `get_session()` to read/write state; nobody touches `st.session_state` directly except this module.

Boundaries per §4.2:
1. Single module accessor, typed, namespaced.
2. Component code does NOT access `st.session_state`. The integration test `test_banner_presence.py`-style pattern will get a sibling test that scans for this.
3. AppSession is a dataclass initialized once per session and stored as the single `_app_session` key in `st.session_state`.
4. Streamlit is optional-imported so tests can exercise AppSession without a Streamlit runtime.

--- USER ---
Produce `state/session.py`.

```python
"""Typed session accessor over Streamlit session state.

All pages and components read/write session values through AppSession.
Only this module touches st.session_state directly.

See streamlit_plan.pdf §4.2.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass  # keep type imports cheap


@dataclass
class RadarFilters:
    data_confidence_floor: float = 50.0
    break_risk_buckets: list[str] = field(default_factory=lambda: ["low", "mid", "top"])
    sectors: list[str] = field(default_factory=list)
    freshness_cutoff_days: int = 14
    show_gated_out: bool = False


@dataclass
class ProviderStatus:
    name: str = "fixture"
    health: str = "ok"  # ok | degraded | unavailable

    @classmethod
    def unknown(cls) -> "ProviderStatus":
        return cls(name="unknown", health="unavailable")


@dataclass
class OverlayFlags:
    intraday_enabled: bool = True
    execution_quality_enabled: bool = True
    microstructure_enabled: bool = False  # v1 stub only


@dataclass
class BasketFlags:
    basket_lab_enabled: bool = True
    basket_shadow_participation_enabled: bool = True
    basket_review_enabled: bool = False  # v1 scaffold
    basket_helper_overlays_enabled: bool = False  # v1.1


@dataclass
class AppSession:
    user_id: str = "gavin"  # tiny-account self-funded; single-user in v1
    persona_id: str = "gavin"
    current_ticker: str | None = None
    snapshot_id: str = "2026-04-15"
    radar_filters: RadarFilters = field(default_factory=RadarFilters)
    risk_cap_pct: float = 5.0
    provider_status: ProviderStatus = field(default_factory=ProviderStatus)
    overlays_enabled: OverlayFlags = field(default_factory=OverlayFlags)
    basket_flags: BasketFlags = field(default_factory=BasketFlags)

    # Basket Lab state
    current_basket_id: str | None = None
    basket_filter_active: bool = False
    basket_view_mode: str = "list"  # list | detail | cluster_compare | shadow_participation | review

    # Allocation user overrides (per-ticker)
    user_overrides: dict[str, dict] = field(default_factory=dict)

    @property
    def persona(self):
        from core.personas import get_persona
        return get_persona(self.persona_id)


def get_session() -> AppSession:
    """Return the per-Streamlit-session AppSession, initializing on first call."""
    try:
        import streamlit as st
    except ImportError:
        # Non-Streamlit context (tests): return a module-level singleton
        global _fallback_session
        if "_fallback_session" not in globals():
            _fallback_session = AppSession()
        return _fallback_session

    if "_app_session" not in st.session_state:
        st.session_state["_app_session"] = AppSession()
    return st.session_state["_app_session"]


def reset_session() -> None:
    """Clear the session (useful for tests and dev)."""
    try:
        import streamlit as st
        if "_app_session" in st.session_state:
            del st.session_state["_app_session"]
    except ImportError:
        global _fallback_session
        if "_fallback_session" in globals():
            del _fallback_session
```

Spec reference:

#### Streamlit Plan §4 — Architecture and state design
{{pdf.streamlit_plan.4}}

--- SUCCESS CRITERIA ---
- `AppSession` is a dataclass with typed fields.
- `get_session()` works under Streamlit and under a test context.
- No component or page needs to access `st.session_state` directly after importing `get_session`.

--- FAILURE HANDLING ---
- `st.session_state` access outside this module → remediate (refactor to use AppSession).
- Missing fields needed by downstream pages → remediate.
