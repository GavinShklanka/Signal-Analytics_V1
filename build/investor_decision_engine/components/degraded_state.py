"""Degraded-state UI component.

Renders a subdued panel when a page's data prerequisites are not met.
Reusable across Radar, Opportunity, Live, Review, and any future page
that needs to communicate an empty or degraded data state.

Styling follows DESIGN_SYSTEM.md §3.2 card variants and §1.3 type scale.
Uses CSS variables defined in static/design_system.css.
"""

import streamlit as st

__all__ = ["render_degraded"]


def render_degraded(reason: str, guidance: str) -> None:
    """Render a degraded-state panel with reason and guidance.

    Args:
        reason: What is degraded (e.g., "All candidates fail Data Confidence gate").
        guidance: Path forward for the user (e.g., "Relax the gate, wait for fresh data.").
    """
    st.markdown(
        f"""
        <div style="
            background: var(--surface-overlay, #EEEAE1);
            border-left: 3px solid var(--border-emphasis-amber, #8B5A1E);
            padding: 20px 24px;
            border-radius: 3px;
            margin: 16px 0;
        ">
            <p style="
                font-family: 'IBM Plex Sans', system-ui, sans-serif;
                font-weight: 500;
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 0.08em;
                color: var(--ink-muted, #8A8A8A);
                margin: 0 0 8px 0;
            ">DEGRADED STATE</p>
            <h3 style="
                font-family: 'Instrument Serif', serif;
                font-size: 17px;
                font-weight: 400;
                font-style: italic;
                color: var(--ink-primary, #1A1F2A);
                margin: 0 0 8px 0;
            ">{reason}</h3>
            <p style="
                font-family: 'IBM Plex Sans', system-ui, sans-serif;
                font-weight: 400;
                font-size: 14px;
                color: var(--ink-secondary, #3E4750);
                margin: 0;
            ">{guidance}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
