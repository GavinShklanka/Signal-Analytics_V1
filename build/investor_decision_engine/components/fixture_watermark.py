"""Fixture watermark component.

Renders a page footer indicating the data backing the current view.

Per DESIGN_SYSTEM.md §4.4 page footer specification.
Per Boundary 6: this component does not access session state directly;
the caller passes snapshot_id and provider as arguments.
"""
from __future__ import annotations

import streamlit as st

from text_locks.locks import FIXTURE_WATERMARK_FORMAT


def render_fixture_watermark(snapshot_id: str, provider: str = "synthetic-fixture-v1") -> None:
    """Render the fixture-watermark footer.

    Args:
        snapshot_id: The current snapshot identifier (e.g., "2026-04-15").
        provider: The data provider tag. Defaults to "synthetic-fixture-v1"
                  for Slice 1 fixture-backed state.

    Renders inline via st.markdown. Returns nothing.
    """
    text = FIXTURE_WATERMARK_FORMAT.format(snapshot_id=snapshot_id, provider=provider)
    st.markdown(
        f'<div class="sa-fixture-watermark" style="border-top: 1px solid #D4D0C8; '
        f'padding: 16px 24px; font-family: \'IBM Plex Mono\', monospace; '
        f'font-size: 11px; color: #8A8A8A;">{text}</div>',
        unsafe_allow_html=True,
    )


__all__ = ["render_fixture_watermark"]
