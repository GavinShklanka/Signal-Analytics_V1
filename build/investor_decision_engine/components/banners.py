"""Banner components.

Components strictly adhering to text-lock convergence.
Banner text MUST explicitly be sourced from text_locks.
"""
import streamlit as st
from text_locks.locks import RESEARCH_ONLY_BANNER, COMPLIANCE_BANNER_SECOND_LINE

__all__ = ['render_research_only_banner', 'render_compliance_banner']

def render_research_only_banner() -> None:
    """Renders the top research-only banner across the page."""
    # Muted dark navy presentation
    st.markdown(
        f"""
        <div style="background-color: #0b1a30; color: #b0c4de; padding: 0.5rem 1rem; 
                    text-align: center; font-size: 0.85rem; font-weight: 500; 
                    border-bottom: 1px solid #1a365d;">
            {RESEARCH_ONLY_BANNER}
        </div>
        """,
        unsafe_allow_html=True
    )

def render_compliance_banner() -> None:
    """Renders the compliance line at the bottom of the page."""
    st.markdown(
        f"""
        <div style="margin-top: 3rem; padding-top: 1rem; border-top: 1px solid #333; 
                    color: #777; font-size: 0.8rem; text-align: center;">
            <p style="margin: 0;">{COMPLIANCE_BANNER_SECOND_LINE}</p>
        </div>
        """,
        unsafe_allow_html=True
    )
