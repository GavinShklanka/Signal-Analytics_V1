import streamlit as st

st.set_page_config(page_title="Signal Analytics", page_icon=None, layout="wide", initial_sidebar_state="expanded")

import os

_css_path = os.path.join(os.path.dirname(__file__), "static", "design_system.css")
if os.path.exists(_css_path):
    with open(_css_path, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

from scoring.no_composite_guard import run_guard as _run_composite_guard

def _render_composite_violation_screen(exc: Exception) -> None:
    st.error("STRUCTURAL BOUNDARY VIOLATED")
    st.markdown(
        "The composite-score guard detected a violation. The app cannot start. "
        "See scoring/no_composite_guard.py for details."
    )
    st.code(str(exc))
    st.stop()

try:
    _run_composite_guard()
except Exception as e:
    _render_composite_violation_screen(e)

from core.engine_mode import CURRENT_ENGINE_MODE, EngineMode

def _render_mode_lock_violation_screen() -> None:
    st.error("ENGINE MODE LOCK VIOLATED")
    st.markdown(
        "This build is locked to EngineMode.PERSONAL_VALIDATION_ONLY. "
        "Changing this requires a canonical update in "
        "docs/canonical/VALIDATION_LAYER_MODE_LOCK.md and legal/compliance review."
    )
    st.stop()

if CURRENT_ENGINE_MODE != EngineMode.PERSONAL_VALIDATION_ONLY:
    _render_mode_lock_violation_screen()

from state.session import init_session, get_session, set_current_persona
import os

init_session()

session = get_session()

_PERSONA_DISPLAY_LABELS = {
    "gavin": "Tactical",
    "aidan": "Compounder",
    "neutral": "Neutral"
}

st.sidebar.markdown("**Signal Analytics**  \n<span style='font-size:11px;color:#8a8a8a;'>v1.0 — internal</span>", unsafe_allow_html=True)

persona_options = ["gavin", "aidan", "neutral"]
current_idx = persona_options.index(session.persona_id) if session.persona_id in persona_options else 2
selected_persona = st.sidebar.selectbox(
    "Research persona", 
    options=persona_options,
    format_func=lambda x: _PERSONA_DISPLAY_LABELS.get(x, x),
    index=current_idx
)
# Only call the setter if the user actually changed the persona (optimization:
# avoids firing set_current_persona on every Streamlit rerun)
if selected_persona != session.persona_id:
    # Guard: during verification tests with mocked streamlit, selectbox may 
    # return a MagicMock. In real Streamlit runtime the return is always a 
    # string from persona_options. This isinstance check prevents mock 
    # artifacts from reaching set_current_persona.
    if isinstance(selected_persona, str) and selected_persona in persona_options:
        set_current_persona(selected_persona)

st.sidebar.caption("Adjusts score weights. Does not change raw facts.")

if os.environ.get("IDE_DEV_MODE") == "1":
    # dev mode snapshot select
    st.sidebar.selectbox("Snapshot", options=["2026-04-15", "2026-04-14"])

pages_primary = [
    st.Page("pages/1_Home.py", title="Home", default=True),
    st.Page("pages/2_Radar.py", title="Radar"),
    st.Page("pages/3_Opportunity.py", title="Opportunity"),
    st.Page("pages/4_Allocation.py", title="Allocation"),
    st.Page("pages/5_Execute.py", title="Execute"),
    st.Page("pages/6_Live.py", title="Live"),
]
pages_holdings = [
    st.Page("pages/7_Portfolio.py", title="Portfolio"),
    st.Page("pages/8_Review.py", title="Review"),
]
pages_learn = [st.Page("pages/9_Learn.py", title="Learn")]
pages_basket = [st.Page("pages/10_Basket_Lab.py", title="Basket Lab")]

nav = st.navigation({
    "Primary flow": pages_primary,
    "Holdings & Review": pages_holdings,
    "Learning": pages_learn,
    "Basket workflow": pages_basket,
})
nav.run()
