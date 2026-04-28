"""Typed session accessor over Streamlit session state.

All pages and components read/write session values through AppSession.
Only this module touches st.session_state directly.

See streamlit_plan.pdf §4.2.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any
from datetime import datetime

from core.personas import get_persona
from data.loaders import load_universe


@dataclass(frozen=True)
class RadarFilters:
    data_confidence_floor: float = 50.0
    break_risk_buckets: list[str] = field(default_factory=lambda: ["low", "mid", "top"])
    sectors: list[str] = field(default_factory=list)
    freshness_cutoff_days: int = 14
    show_gated_out: bool = False


@dataclass(frozen=True)
class ProviderStatus:
    name: str = "fixture"
    health: str = "ok"  # ok | degraded | unavailable

    @classmethod
    def unknown(cls) -> "ProviderStatus":
        return cls(name="unknown", health="unavailable")


@dataclass(frozen=True)
class OverlayFlags:
    intraday_enabled: bool = True
    execution_quality_enabled: bool = True
    microstructure_enabled: bool = False  # v1 stub only


@dataclass(frozen=True)
class BasketFlags:
    basket_lab_enabled: bool = True
    basket_shadow_participation_enabled: bool = True
    basket_review_enabled: bool = False  # v1 scaffold
    basket_helper_overlays_enabled: bool = False  # v1.1


@dataclass(frozen=True)
class AppSession:
    user_id: str = "self"  # Signal Analytics Invariant 14: hardcoded to "self"
    persona_id: str = "neutral"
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

    basket_drafts: list[dict] = field(default_factory=list)
    ui_preferences: dict = field(default_factory=dict)

    # Allocation user overrides (per-ticker)
    user_overrides: dict[str, dict] = field(default_factory=dict)

    @property
    def persona(self) -> Any:
        from core.personas import get_persona
        return get_persona(self.persona_id)


_SESSION_KEY = "_app_session"


def init_session() -> None:
    """Idempotent initialization, run at every page load."""
    try:
        import streamlit as st
        state_dict: Any = st.session_state
    except ImportError:
        global _fallback_state
        if "_fallback_state" not in globals():
            _fallback_state = {}
        state_dict = _fallback_state

    if _SESSION_KEY not in state_dict:
        state_dict[_SESSION_KEY] = AppSession()


def get_session() -> AppSession:
    """Return the per-Streamlit-session AppSession."""
    try:
        import streamlit as st
        state_dict: Any = st.session_state
    except ImportError:
        global _fallback_state
        if "_fallback_state" not in globals():
            _fallback_state = {}
        state_dict = _fallback_state

    if _SESSION_KEY not in state_dict:
        state_dict[_SESSION_KEY] = AppSession()
    return state_dict[_SESSION_KEY]


def _update_session(**kwargs: Any) -> None:
    """Pure-update internal helper replacing fields on the frozen dataclass."""
    try:
        import streamlit as st
        state_dict: Any = st.session_state
    except ImportError:
        global _fallback_state
        if "_fallback_state" not in globals():
            _fallback_state = {}
        state_dict = _fallback_state

    current = get_session()
    state_dict[_SESSION_KEY] = replace(current, **kwargs)


def reset_session() -> None:
    """Clear the session (useful for tests and dev)."""
    try:
        import streamlit as st
        if "_app_session" in st.session_state:
            del st.session_state["_app_session"]
    except ImportError:
        global _fallback_state
        if "_fallback_state" in globals():
            if _SESSION_KEY in _fallback_state:
                del _fallback_state[_SESSION_KEY]


# -----------------------------------------------------------------------------
# Setters with validation
# -----------------------------------------------------------------------------

def set_current_persona(persona_id: str) -> None:
    try:
        get_persona(persona_id)
    except (KeyError, ValueError) as e:
        raise ValueError(f"Invalid persona_id: {persona_id!r}") from e
    _update_session(persona_id=persona_id)


def set_current_ticker(ticker: str) -> None:
    universe = {u.ticker for u in load_universe()}
    if ticker not in universe:
        raise ValueError(f"Ticker {ticker!r} not in universe")
    _update_session(current_ticker=ticker.upper().strip())


def set_current_snapshot_id(snapshot_id: str) -> None:
    try:
        datetime.strptime(snapshot_id.strip(), "%Y-%m-%d")
    except (ValueError, TypeError) as e:
        raise ValueError(f"Invalid snapshot_id: {snapshot_id!r}. Must be YYYY-MM-DD formatted string.") from e
    _update_session(snapshot_id=snapshot_id.strip())


def add_basket_draft(draft: dict) -> None:
    if not isinstance(draft, dict) or not draft:
        raise ValueError("Invalid draft: Draft must be a populated dictionary.")
    current = get_session()
    drafts = list(current.basket_drafts)
    drafts.append(draft)
    _update_session(basket_drafts=drafts)


def clear_basket_drafts() -> None:
    _update_session(basket_drafts=[])
