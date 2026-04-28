"""Driver attribution component.

Renders lists of score drivers with methodology attribution.
"""
import streamlit as st
from typing import Any

__all__ = ['render_driver_panel']

def render_driver_panel(drivers: list[Any], title: str, max_count: int = 3) -> None:
    """Renders a short list of top drivers.
    
    Accepts drivers with attributes:
      - name: str
      - weight: float 
      - direction: str
      - scorer_name: str (Invariant 11 enforcement)
    """
    st.markdown(f'<div style="font-size: 0.85rem; font-weight: 600; color: #94a3b8; margin-bottom: 0.5rem;">{title}</div>', unsafe_allow_html=True)
    
    if not drivers:
        st.markdown('<div style="font-size: 0.75rem; color: #64748b;">No drivers present.</div>', unsafe_allow_html=True)
        return
        
    for i, d in enumerate(drivers[:max_count]):
        # Extract fields safely, assuming they might be objects or dicts
        name = getattr(d, 'name', d.get('name', 'Unknown') if isinstance(d, dict) else 'Unknown')
        weight = getattr(d, 'weight', d.get('weight', 0.0) if isinstance(d, dict) else 0.0)
        direction = getattr(d, 'direction', d.get('direction', 'neutral') if isinstance(d, dict) else 'neutral')
        scorer_name = getattr(d, 'scorer_name', d.get('scorer_name', 'unknown') if isinstance(d, dict) else 'unknown')

        if weight > 0:
            color = "#4ade80"  # Green
            sign = "+"
        elif weight < 0:
            color = "#ff6b6b"  # Red
            sign = ""
        else:
            color = "#94a3b8"  # Gray
            sign = ""

        # Construct markup matching the strict aesthetic requirement
        st.markdown(
            f"""
            <div style="display: flex; justify-content: space-between; align-items: baseline; 
                        margin-bottom: 0.25rem; font-size: 0.75rem; border-bottom: 1px dashed #334155; padding-bottom: 0.2rem;">
                <div style="flex: 1;">
                    <span style="color: #cbd5e1;">{name}</span>
                    <span style="color: #64748b; font-size: 0.65rem; margin-left: 0.5rem; text-transform: uppercase;">[{scorer_name}]</span>
                </div>
                <div style="font-weight: 600; color: {color}; margin-left: 1rem;">
                    {sign}{weight:.1f}
                </div>
            </div>
            """, 
            unsafe_allow_html=True
        )
