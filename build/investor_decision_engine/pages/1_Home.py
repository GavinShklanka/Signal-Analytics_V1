"""Home page — orientation, environment verdict, routing cards.

Governed by slice-1-foundation/prompts/50_pages/50_home.md
Visuals governed by DESIGN_SYSTEM.md.
"""
from __future__ import annotations

from datetime import datetime, timezone

import streamlit as st

from state.session import get_session
from components.banners import render_research_only_banner, render_compliance_banner
from components.fixture_watermark import render_fixture_watermark
from core.freshness import evaluate_environment
from data.loaders import load_universe, load_feature_bundle, FixtureValidationError
from core.personas import PERSONA_REGISTRY
from scoring.engine import evaluate_universe

from text_locks.locks import (
    HOME_VERDICT_TACTICAL_NORMAL,
    HOME_VERDICT_TACTICAL_DEGRADED,
    HOME_VERDICT_RESEARCH_ONLY,
    HOME_DELTA_NO_PRIOR_SNAPSHOT,
    HOME_DELTA_NO_BASKETS,
    HOME_DELTA_NO_THESES,
)

def render_page() -> None:
    # Boundary 5: explicitly call banners
    render_research_only_banner()
    render_compliance_banner()

    # Boundary 6: read state via get_session, no direct access
    session = get_session()

    # Evaluate environment
    universe = load_universe()
    bundles = []
    snapshot_captured_at = None
    
    for entry in universe:
        try:
            b = load_feature_bundle(entry.ticker, session.snapshot_id)
            bundles.append(b)
            if snapshot_captured_at is None:
                snapshot_captured_at = b.captured_at
        except FixtureValidationError:
            continue
            
    if not snapshot_captured_at:
        snapshot_captured_at = datetime.now(timezone.utc)
        
    now_utc = datetime.now(timezone.utc)
    env_state = evaluate_environment(snapshot_captured_at, now_utc)
    days_old = (now_utc - snapshot_captured_at).days

    # Score universe to get Data Confidence gate counts
    persona = PERSONA_REGISTRY[session.persona_id]
    payloads = evaluate_universe(bundles, persona)
    
    passes_gate = sum(1 for p in payloads if p.data_confidence.value >= 40)
    fails_gate = len(universe) - passes_gate
    m_events = 0

    if env_state == "tactical_normal":
        verdict_text = HOME_VERDICT_TACTICAL_NORMAL.format(N=passes_gate, M=m_events)
        verdict_class = "sa-card--verdict-positive"
    elif env_state == "tactical_degraded":
        verdict_text = HOME_VERDICT_TACTICAL_DEGRADED.format(days=days_old, N=fails_gate)
        verdict_class = "sa-card--verdict-warning"
    else:
        verdict_text = HOME_VERDICT_RESEARCH_ONLY.format(days=days_old)
        verdict_class = "sa-card--verdict-negative"

    # Verdict Header
    st.markdown(
        f'<div class="{verdict_class}">'
        f'<h1 style="font-family: \'Instrument Serif\', serif; font-size: 42px; font-weight: 400; line-height: 1.15; margin-bottom: 0;">Signal Analytics</h1>'
        f'<div style="font-family: \'Instrument Serif\', serif; font-size: 28px; font-style: italic; line-height: 1.2; color: var(--ink-secondary); margin-bottom: 40px;">{verdict_text}</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    # 4 Routing Cards in 2x2 Grid
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
            '<div class="sa-card" style="background: var(--surface-card); border: 1px solid var(--border-default); padding: 24px; border-radius: 3px; margin-bottom: 16px;">'
            '<h2 style="font-family: \'Instrument Serif\', serif; font-size: 22px; font-weight: 400; margin-top: 0; margin-bottom: 8px;">Scan candidates</h2>'
            '<div style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 14px; margin-bottom: 16px;">Gated ranking of your universe</div>'
            f'<div style="font-family: \'IBM Plex Mono\', monospace; font-size: 18px; font-weight: 500;">{passes_gate} passes gate</div>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Open Radar →", key="btn_radar", use_container_width=True):
            st.switch_page("pages/2_Radar.py")

    with col2:
        st.markdown(
            '<div class="sa-card" style="background: var(--surface-card); border: 1px solid var(--border-default); padding: 24px; border-radius: 3px; margin-bottom: 16px;">'
            '<h2 style="font-family: \'Instrument Serif\', serif; font-size: 22px; font-weight: 400; margin-top: 0; margin-bottom: 8px;">Monitor open theses</h2>'
            '<div style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 14px; margin-bottom: 16px;">0 entries in journal</div>'
            '<div style="font-family: \'IBM Plex Mono\', monospace; font-size: 18px; font-weight: 500;">0 statuses</div>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Open Live →", key="btn_live", use_container_width=True):
            st.switch_page("pages/6_Live.py")

    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown(
            '<div class="sa-card" style="background: var(--surface-card); border: 1px solid var(--border-default); padding: 24px; border-radius: 3px; margin-bottom: 16px;">'
            '<h2 style="font-family: \'Instrument Serif\', serif; font-size: 22px; font-weight: 400; margin-top: 0; margin-bottom: 8px;">Review history</h2>'
            '<div style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 14px; margin-bottom: 16px;">New forward returns available</div>'
            '<div style="font-family: \'IBM Plex Mono\', monospace; font-size: 18px; font-weight: 500;">0 entries evaluable</div>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Open Review →", key="btn_review", use_container_width=True):
            st.switch_page("pages/8_Review.py")

    with col4:
        st.markdown(
            '<div class="sa-card sa-card--parallel" style="background: var(--surface-card); border: 1px dashed var(--border-dashed); padding: 24px; border-radius: 3px; margin-bottom: 16px;">'
            '<h2 style="font-family: \'Instrument Serif\', serif; font-size: 18px; font-weight: 400; margin-top: 0; margin-bottom: 8px;">Basket Lab</h2>'
            '<div style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 14px; margin-bottom: 16px;">0 baskets defined / followed</div>'
            '<div style="font-family: \'IBM Plex Mono\', monospace; font-size: 18px; font-weight: 500;">0 draft count</div>'
            '</div>',
            unsafe_allow_html=True
        )
        if st.button("Open Basket Lab →", key="btn_basket", use_container_width=True):
            st.switch_page("pages/9_Basket_Lab.py")

    # What changed in this snapshot
    st.markdown(
        '<h3 style="font-family: \'Instrument Serif\', serif; font-size: 17px; font-style: italic; font-weight: 400; margin-top: 40px; margin-bottom: 16px;">What changed in this snapshot</h3>',
        unsafe_allow_html=True
    )
    
    st.markdown(
        f'<div style="display: flex; gap: 16px; margin-bottom: 40px;">'
        f'<div style="flex: 1; background: var(--surface-card); border: 1px solid var(--border-default); padding: 16px; border-radius: 3px;">'
        f'<div style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 13px;">{HOME_DELTA_NO_PRIOR_SNAPSHOT}</div>'
        f'</div>'
        f'<div style="flex: 1; background: var(--surface-card); border: 1px solid var(--border-default); padding: 16px; border-radius: 3px;">'
        f'<div style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 13px;">{HOME_DELTA_NO_BASKETS}</div>'
        f'</div>'
        f'<div style="flex: 1; background: var(--surface-card); border: 1px solid var(--border-default); padding: 16px; border-radius: 3px;">'
        f'<div style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 13px;">{HOME_DELTA_NO_THESES}</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

    render_fixture_watermark(snapshot_id=session.snapshot_id)

if __name__ == "__main__":
    render_page()
