"""Radar — gated candidate ranking page.

Sort order is GATED, not BLENDED:
  1. Data Confidence gate (pass / fail)
  2. Break Risk bucket (low / mid / top)
  3. Opportunity rank (descending)
  4. Freshness tiebreak (newest first)

Per source spec PAGE-51-radar and DESIGN_SYSTEM.md.
"""
from __future__ import annotations

from datetime import datetime, timezone
from io import StringIO
import csv

import streamlit as st

from state.session import get_session, set_current_ticker
from components.banners import render_research_only_banner, render_compliance_banner
from components.score_trio import render_compact
from components.freshness_chip import render_freshness_chip
from components.fixture_watermark import render_fixture_watermark
from components.degraded_state import render_degraded
from core.payloads import ScorePayload, ScoreStatus
from core.personas import PERSONA_REGISTRY, get_persona
from data.loaders import load_universe, load_feature_bundle, load_qualitative_synthesis, FixtureValidationError
from scoring.engine import evaluate_universe
from scoring.break_risk_buckets import bucket_break_risk
from scoring.execution_quality import advise
from text_locks.locks import (
    RADAR_SORT_REMINDER,
    RADAR_TITLE,
    RADAR_SUBTITLE_FORMAT,
    RADAR_EMPTY_STATE_REASON,
    RADAR_EMPTY_STATE_GUIDANCE,
    RADAR_BELOW_GATE_CHIP,
    RADAR_FILTER_DC_FLOOR,
    RADAR_FILTER_BR_BUCKETS,
    RADAR_FILTER_SECTOR,
    RADAR_FILTER_FRESHNESS,
    RADAR_TOGGLE_SHOW_GATED_OUT,
    RADAR_EXPORT_BUTTON,
)

# ---------------------------------------------------------------------------
# Banners (Boundary 5: explicit per-page calls)
# ---------------------------------------------------------------------------
render_research_only_banner()
render_compliance_banner()

# ---------------------------------------------------------------------------
# Session
# ---------------------------------------------------------------------------
session = get_session()
persona = get_persona(session.persona_id)

_PERSONA_DISPLAY = {
    "gavin": "Tactical",
    "aidan": "Compounder",
    "neutral": "Neutral",
}

# ---------------------------------------------------------------------------
# Title block
# ---------------------------------------------------------------------------
st.markdown(
    f'<h1 style="font-family: \'Instrument Serif\', serif; font-size: 42px; '
    f'font-weight: 400; line-height: 1.15; color: var(--ink-primary); '
    f'margin-bottom: 4px;">{RADAR_TITLE}</h1>',
    unsafe_allow_html=True,
)
st.markdown(
    f'<p style="font-family: \'Instrument Serif\', serif; font-size: 28px; '
    f'font-weight: 400; font-style: italic; line-height: 1.2; '
    f'color: var(--ink-secondary); margin-top: 0;">'
    f'{RADAR_SUBTITLE_FORMAT.format(snapshot_id=session.snapshot_id)}</p>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Filter row
# ---------------------------------------------------------------------------
filter_cols = st.columns([2, 2, 2, 2, 2])

with filter_cols[0]:
    st.markdown(
        f'<div style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 11px; '
        f'font-weight: 500; text-transform: uppercase; letter-spacing: 0.08em; '
        f'color: var(--ink-muted); margin-bottom: 4px;">PERSONA</div>'
        f'<div style="font-family: \'IBM Plex Mono\', monospace; font-size: 14px; '
        f'color: var(--ink-primary);">{_PERSONA_DISPLAY.get(session.persona_id, session.persona_id)}</div>',
        unsafe_allow_html=True,
    )

with filter_cols[1]:
    dc_floor = st.slider(RADAR_FILTER_DC_FLOOR, min_value=0, max_value=100, value=50, step=5)

with filter_cols[2]:
    br_bucket_options = ["Top", "Mid", "Low"]
    br_buckets_selected = st.multiselect(RADAR_FILTER_BR_BUCKETS, options=br_bucket_options, default=br_bucket_options)

with filter_cols[3]:
    # Populate sectors from universe
    universe_entries = load_universe()
    all_sectors = sorted({u.sector for u in universe_entries})
    sectors_selected = st.multiselect(RADAR_FILTER_SECTOR, options=all_sectors, default=all_sectors)

with filter_cols[4]:
    freshness_cutoff = st.slider(RADAR_FILTER_FRESHNESS, min_value=0, max_value=30, value=7)

# ---------------------------------------------------------------------------
# Sort reminder (verbatim from text locks)
# ---------------------------------------------------------------------------
st.caption(RADAR_SORT_REMINDER)

# ---------------------------------------------------------------------------
# Compute payloads
# ---------------------------------------------------------------------------
try:
    bundles = []
    for entry in universe_entries:
        try:
            bundle = load_feature_bundle(entry.ticker, session.snapshot_id)
            bundles.append(bundle)
        except FixtureValidationError:
            pass  # skip tickers with missing fixture data

    payloads = evaluate_universe(bundles, persona)
except Exception as e:
    render_degraded(reason="Scoring engine error", guidance=str(e))
    payloads = []

# ---------------------------------------------------------------------------
# Ticker-to-name and ticker-to-sector maps (from universe)
# ---------------------------------------------------------------------------
_ticker_name = {u.ticker: u.name for u in universe_entries}
_ticker_sector = {u.ticker: u.sector for u in universe_entries}

# ---------------------------------------------------------------------------
# Gated sort key (verbatim from source spec)
# ---------------------------------------------------------------------------
def gated_sort_key(payload: ScorePayload, dc_floor_val: float) -> tuple:
    dc_passes_gate = payload.data_confidence.value >= dc_floor_val
    break_risk_bucket = bucket_break_risk(payload.break_risk.value)
    break_risk_ordinal = {"low": 0, "mid": 1, "top": 2}[break_risk_bucket]
    return (
        0 if dc_passes_gate else 1,
        break_risk_ordinal,
        -payload.opportunity.value,
        -(payload.computed_at.timestamp()),
    )


# ---------------------------------------------------------------------------
# Apply filters and split into passing / gated-out
# ---------------------------------------------------------------------------
sorted_payloads = sorted(payloads, key=lambda p: gated_sort_key(p, float(dc_floor)))

passing = []
gated_out = []

br_buckets_lower = {b.lower() for b in br_buckets_selected}

for p in sorted_payloads:
    bucket = bucket_break_risk(p.break_risk.value)
    sector = _ticker_sector.get(p.ticker, "")
    snapshot_age = (datetime.now(timezone.utc) - p.computed_at).days

    # Gate check
    if p.data_confidence.value < float(dc_floor):
        gated_out.append(p)
        continue

    # Filter: Break Risk bucket
    if bucket not in br_buckets_lower:
        continue

    # Filter: Sector
    if sector not in sectors_selected:
        continue

    # Filter: Freshness cutoff
    if snapshot_age > freshness_cutoff:
        continue

    passing.append(p)

# ---------------------------------------------------------------------------
# Empty state guard
# ---------------------------------------------------------------------------
if not passing:
    render_degraded(reason=RADAR_EMPTY_STATE_REASON, guidance=RADAR_EMPTY_STATE_GUIDANCE)

# ---------------------------------------------------------------------------
# Qualitative availability map
# ---------------------------------------------------------------------------
_qual_available: dict[str, bool] = {}
for p in payloads:
    try:
        qs = load_qualitative_synthesis(p.ticker)
        _qual_available[p.ticker] = qs is not None
    except Exception:
        _qual_available[p.ticker] = False


# ---------------------------------------------------------------------------
# Helper: render EQ dot HTML
# ---------------------------------------------------------------------------
def _eq_dot_html(level: str) -> str:
    color_map = {
        "GREEN": "var(--status-positive, #3F6B4E)",
        "YELLOW": "var(--status-warning, #8B5A1E)",
        "RED": "var(--status-negative, #7C2D12)",
    }
    color = color_map.get(level, "var(--ink-muted)")
    return (
        f'<span style="display: inline-block; width: 8px; height: 8px; '
        f'border-radius: 50%; background: {color};"></span>'
    )


# ---------------------------------------------------------------------------
# Helper: render freshness chip HTML inline (for table cell)
# ---------------------------------------------------------------------------
def _freshness_chip_html(payload: ScorePayload) -> str:
    age = (datetime.now(timezone.utc) - payload.computed_at).days
    if age <= 2:
        bg = "var(--status-positive-bg, #D4E3DA)"
        fg = "var(--status-positive, #3F6B4E)"
        label = f"Fresh · {age}d"
    elif age <= 7:
        bg = "var(--status-warning-bg, #EFE0C9)"
        fg = "var(--status-warning, #8B5A1E)"
        label = f"Stale · {age}d"
    else:
        bg = "var(--status-negative-bg, #E8D0C4)"
        fg = "var(--status-negative, #7C2D12)"
        label = f"Stale · {age}d"
    return (
        f'<span style="display: inline-block; padding: 3px 10px; '
        f'border-radius: 10px; font-family: \'IBM Plex Sans\', sans-serif; '
        f'font-weight: 500; font-size: 11px; background: {bg}; color: {fg};">'
        f'{label}</span>'
    )


# ---------------------------------------------------------------------------
# Helper: render score trio HTML inline (for table cell)
# ---------------------------------------------------------------------------
def _score_trio_html(p: ScorePayload) -> str:
    """Renders three compact score bars inline for a table row."""
    bars = []
    configs = [
        ("OPP", p.opportunity.value, p.opportunity.value >= 60),
        ("BR", p.break_risk.value, p.break_risk.value < 50),
        ("DC", p.data_confidence.value, p.data_confidence.value >= 60),
    ]
    for label, value, is_good in configs:
        fill_color = "var(--status-positive, #3F6B4E)" if is_good else "var(--status-warning, #8B5A1E)"
        width_pct = max(min(value, 100), 0)
        bars.append(
            f'<div style="display: inline-block; width: 60px; margin-right: 4px; vertical-align: middle;">'
            f'<div style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 8.5px; '
            f'text-transform: uppercase; color: var(--ink-muted, #8A8A8A); margin-bottom: 1px;">{label}</div>'
            f'<div style="position: relative; height: 18px; background: var(--border-default, #D4D0C8); '
            f'border-radius: 2px; overflow: hidden;">'
            f'<div style="height: 100%; width: {width_pct}%; background: {fill_color}; '
            f'border-radius: 2px;"></div>'
            f'<span style="position: absolute; top: 1px; left: 4px; font-family: \'IBM Plex Mono\', monospace; '
            f'font-size: 11px; font-weight: 500; color: var(--surface-card, #FFFFFF);">{value:.0f}</span>'
            f'</div></div>'
        )
    return "".join(bars)


# ---------------------------------------------------------------------------
# Main table rendering
# ---------------------------------------------------------------------------
if passing:
    # Build table HTML
    header_style = (
        "font-family: 'IBM Plex Sans', sans-serif; font-weight: 500; font-size: 11px; "
        "text-transform: uppercase; letter-spacing: 0.05em; padding: 10px 14px; "
        "background: var(--page-bg, #F8F6F2); color: var(--ink-secondary, #3E4750); "
        "text-align: left; border-bottom: 1px solid var(--border-default, #D4D0C8);"
    )
    cell_style = (
        "padding: 10px 14px; border-bottom: 1px solid var(--border-default, #D4D0C8); "
        "font-family: 'IBM Plex Sans', sans-serif; font-size: 14px; color: var(--ink-primary, #1A1F2A); "
        "vertical-align: middle;"
    )
    mono_cell_style = (
        "padding: 10px 14px; border-bottom: 1px solid var(--border-default, #D4D0C8); "
        "font-family: 'IBM Plex Mono', monospace; font-size: 13px; color: var(--ink-primary, #1A1F2A); "
        "vertical-align: middle;"
    )

    rows_html = []
    for rank, p in enumerate(passing, start=1):
        ticker = p.ticker
        name = _ticker_name.get(ticker, ticker)
        snapshot_age = (datetime.now(timezone.utc) - p.computed_at).days
        eq_level = advise(p, snapshot_age)
        qual_mark = "&#10003;" if _qual_available.get(ticker, False) else "&#8212;"
        last_updated = p.computed_at.strftime("%Y-%m-%d")

        row_bg = "var(--surface-card, #FFFFFF)" if rank % 2 == 1 else "var(--surface-overlay, #EEEAE1)"

        rows_html.append(
            f'<tr style="background: {row_bg};" '
            f'onmouseover="this.style.background=\'var(--page-bg, #F8F6F2)\'" '
            f'onmouseout="this.style.background=\'{row_bg}\'">'
            f'<td style="{mono_cell_style}">{rank}</td>'
            f'<td style="{mono_cell_style} font-weight: 500;">{ticker}</td>'
            f'<td style="{cell_style}">{name}</td>'
            f'<td style="{cell_style}">{_score_trio_html(p)}</td>'
            f'<td style="{cell_style}">{_freshness_chip_html(p)}</td>'
            f'<td style="{cell_style} text-align: center;">{qual_mark}</td>'
            f'<td style="{cell_style} text-align: center;">{_eq_dot_html(eq_level)}</td>'
            f'<td style="{mono_cell_style}">{last_updated}</td>'
            f'</tr>'
        )

    table_html = (
        f'<table style="width: 100%; border-collapse: collapse; background: var(--surface-card, #FFFFFF); '
        f'border: 1px solid var(--border-default, #D4D0C8);">'
        f'<thead><tr>'
        f'<th style="{header_style}">Rank</th>'
        f'<th style="{header_style}">Ticker</th>'
        f'<th style="{header_style}">Name</th>'
        f'<th style="{header_style}">Scores</th>'
        f'<th style="{header_style}">Freshness</th>'
        f'<th style="{header_style} text-align: center;">Qual</th>'
        f'<th style="{header_style} text-align: center;">EQ</th>'
        f'<th style="{header_style}">Updated</th>'
        f'</tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody>'
        f'</table>'
    )

    st.markdown(table_html, unsafe_allow_html=True)

    # Ticker routing buttons (below table)
    st.markdown(
        '<p style="font-family: \'IBM Plex Sans\', sans-serif; font-size: 11px; '
        'color: var(--ink-muted); margin-top: 8px;">Click a ticker to open Opportunity detail:</p>',
        unsafe_allow_html=True,
    )
    btn_cols = st.columns(min(len(passing), 10))
    for idx, p in enumerate(passing):
        col_idx = idx % len(btn_cols)
        with btn_cols[col_idx]:
            if st.button(p.ticker, key=f"radar_ticker_{p.ticker}"):
                set_current_ticker(p.ticker)
                st.switch_page("pages/3_Opportunity.py")

# ---------------------------------------------------------------------------
# Gated-out toggle
# ---------------------------------------------------------------------------
show_gated = st.toggle(RADAR_TOGGLE_SHOW_GATED_OUT, value=False, key="radar_show_gated_out")

if show_gated and gated_out:
    st.markdown(
        '<div style="opacity: 0.45;">',
        unsafe_allow_html=True,
    )

    gated_header_style = (
        "font-family: 'IBM Plex Sans', sans-serif; font-weight: 500; font-size: 11px; "
        "text-transform: uppercase; letter-spacing: 0.05em; padding: 10px 14px; "
        "background: var(--page-bg, #F8F6F2); color: var(--ink-secondary, #3E4750); "
        "text-align: left; border-bottom: 1px solid var(--border-default, #D4D0C8);"
    )
    gated_cell_style = (
        "padding: 10px 14px; border-bottom: 1px solid var(--border-default, #D4D0C8); "
        "font-family: 'IBM Plex Sans', sans-serif; font-size: 14px; "
        "color: var(--ink-primary, #1A1F2A); vertical-align: middle;"
    )
    gated_mono_style = (
        "padding: 10px 14px; border-bottom: 1px solid var(--border-default, #D4D0C8); "
        "font-family: 'IBM Plex Mono', monospace; font-size: 13px; "
        "color: var(--ink-primary, #1A1F2A); vertical-align: middle;"
    )

    below_gate_chip = (
        f'<span style="display: inline-block; padding: 3px 10px; border-radius: 10px; '
        f'font-family: \'IBM Plex Sans\', sans-serif; font-weight: 500; font-size: 11px; '
        f'background: var(--status-negative-bg, #E8D0C4); '
        f'color: var(--status-negative, #7C2D12);">{RADAR_BELOW_GATE_CHIP}</span>'
    )

    gated_rows = []
    for p in gated_out:
        ticker = p.ticker
        name = _ticker_name.get(ticker, ticker)
        dc_reason = f"DC {p.data_confidence.value:.0f} < gate {dc_floor}"

        gated_rows.append(
            f'<tr style="background: var(--page-bg, #F8F6F2);">'
            f'<td style="{gated_mono_style} font-weight: 500;">{ticker}</td>'
            f'<td style="{gated_cell_style}">{name}</td>'
            f'<td style="{gated_cell_style}">{below_gate_chip}</td>'
            f'<td style="{gated_cell_style}">{dc_reason}</td>'
            f'<td style="{gated_mono_style}">{p.data_confidence.value:.0f}</td>'
            f'</tr>'
        )

    gated_table = (
        f'<table style="width: 100%; border-collapse: collapse; background: var(--page-bg, #F8F6F2); '
        f'border: 1px solid var(--border-default, #D4D0C8); margin-top: 16px;">'
        f'<thead><tr>'
        f'<th style="{gated_header_style}">Ticker</th>'
        f'<th style="{gated_header_style}">Name</th>'
        f'<th style="{gated_header_style}">Status</th>'
        f'<th style="{gated_header_style}">Reason</th>'
        f'<th style="{gated_header_style}">DC Value</th>'
        f'</tr></thead>'
        f'<tbody>{"".join(gated_rows)}</tbody>'
        f'</table>'
    )

    st.markdown(gated_table, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# CSV export (sidebar, stdlib csv only — no pandas)
# ---------------------------------------------------------------------------
if st.sidebar.button(RADAR_EXPORT_BUTTON, key="radar_export_csv"):
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Rank", "Ticker", "Name", "Opportunity", "Break_Risk",
        "Data_Confidence", "Bucket", "EQ", "Snapshot_Age_Days", "Computed_At",
    ])
    for rank, p in enumerate(passing, start=1):
        snapshot_age = (datetime.now(timezone.utc) - p.computed_at).days
        eq_level = advise(p, snapshot_age)
        bucket = bucket_break_risk(p.break_risk.value)
        writer.writerow([
            rank,
            p.ticker,
            _ticker_name.get(p.ticker, p.ticker),
            f"{p.opportunity.value:.1f}",
            f"{p.break_risk.value:.1f}",
            f"{p.data_confidence.value:.1f}",
            bucket,
            eq_level,
            snapshot_age,
            p.computed_at.isoformat(),
        ])
    csv_string = output.getvalue()
    st.sidebar.download_button(
        label="Download CSV",
        data=csv_string,
        file_name=f"signal_analytics_radar_{session.snapshot_id}.csv",
        mime="text/csv",
        key="radar_download_csv",
    )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
render_fixture_watermark(snapshot_id=session.snapshot_id)
