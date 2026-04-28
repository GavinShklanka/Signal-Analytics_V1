"""Score trio component.

Renders opportunity, break risk, and data confidence.
NO combining elements. Boundary 1 strict enforcement.
"""
from __future__ import annotations

import streamlit as st
from core.payloads import ScorePayload, ScoreStatus
from .freshness_chip import render_freshness_chip

__all__ = ['render_full', 'render_compact']

def _get_status_color(status: ScoreStatus) -> str:
    if status == ScoreStatus.OK:
        return "#4ade80"  # Green
    elif status == ScoreStatus.DEGRADED:
        return "#fde047"  # Yellow
    else:
        return "#ff6b6b"  # Red

def render_compact(payload: ScorePayload) -> None:
    """Compact view for Radar rows."""
    st.markdown(
        f"""
        <div style="display: flex; gap: 0.5rem; align-items: center; justify-content: flex-start;">
            <div style="width: 3rem; text-align: center; background: #0f172a; border-radius: 4px; padding: 0.2rem;">
                <div style="font-size: 0.6rem; color: #94a3b8; margin-bottom: 0.1rem;">OPP</div>
                <div style="font-size: 0.8rem; font-weight: bold; color: {'#4ade80' if payload.opportunity.value > 60 else '#94a3b8'};">{payload.opportunity.value:.0f}</div>
            </div>
            <div style="width: 3rem; text-align: center; background: #0f172a; border-radius: 4px; padding: 0.2rem;">
                <div style="font-size: 0.6rem; color: #94a3b8; margin-bottom: 0.1rem;">BRK</div>
                <div style="font-size: 0.8rem; font-weight: bold; color: {'#ff6b6b' if payload.break_risk.value > 66.66 else '#94a3b8'};">{payload.break_risk.value:.0f}</div>
            </div>
            <div style="width: 3rem; text-align: center; background: #0f172a; border-radius: 4px; padding: 0.2rem; border: 1px solid {_get_status_color(payload.data_confidence.status)};">
                <div style="font-size: 0.6rem; color: #94a3b8; margin-bottom: 0.1rem;">DC</div>
                <div style="font-size: 0.8rem; font-weight: bold; color: {'#4ade80' if payload.data_confidence.value > 60 else '#94a3b8'};">{payload.data_confidence.value:.0f}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

def render_full(payload: ScorePayload) -> None:
    """Full view for Opportunity view."""
    
    cols = st.columns(3)
    
    # 1. Opportunity
    with cols[0]:
        st.markdown('<div style="font-size: 0.85rem; font-weight: 600; color: #94a3b8; margin-bottom: 0.5rem; text-transform: uppercase;">Opportunity</div>', unsafe_allow_html=True)
        if payload.opportunity.status == ScoreStatus.UNAVAILABLE:
            st.markdown('<div style="font-size: 1.5rem; color: #475569;">Unavailable</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div style="font-size: 2.5rem; font-weight: bold; color: #f8fafc;">{payload.opportunity.value:.1f}</div>', unsafe_allow_html=True)
        render_freshness_chip(payload.opportunity.freshness)

    # 2. Break Risk
    with cols[1]:
        st.markdown('<div style="font-size: 0.85rem; font-weight: 600; color: #94a3b8; margin-bottom: 0.5rem; text-transform: uppercase;">Break Risk</div>', unsafe_allow_html=True)
        if payload.break_risk.status == ScoreStatus.UNAVAILABLE:
            st.markdown('<div style="font-size: 1.5rem; color: #475569;">Unavailable</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div style="font-size: 2.5rem; font-weight: bold; color: #f8fafc;">{payload.break_risk.value:.1f}</div>', unsafe_allow_html=True)
        render_freshness_chip(payload.break_risk.freshness)

    # 3. Data Confidence
    with cols[2]:
        st.markdown('<div style="font-size: 0.85rem; font-weight: 600; color: #94a3b8; margin-bottom: 0.5rem; text-transform: uppercase;">Data Confidence</div>', unsafe_allow_html=True)
        if payload.data_confidence.status == ScoreStatus.UNAVAILABLE:
            st.markdown('<div style="font-size: 1.5rem; color: #475569;">Unavailable</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div style="font-size: 2.5rem; font-weight: bold; color: {_get_status_color(payload.data_confidence.status)};">{payload.data_confidence.value:.1f}</div>', unsafe_allow_html=True)
            st.caption(f"Status: {payload.data_confidence.status.name}")
        render_freshness_chip(payload.data_confidence.freshness)
