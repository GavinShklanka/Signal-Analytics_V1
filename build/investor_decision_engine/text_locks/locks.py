from typing import Final

RESEARCH_ONLY_BANNER: Final[str] = "Research-only decision-support. Not an order. Not a trade. Not a broker."
COMPLIANCE_BANNER_SECOND_LINE: Final[str] = "Mode: Personal Validation Only. Research-first internal validation. No broker connection. No external-capital mode. No public advisory or PM use."
EXECUTE_SUBTITLE: Final[str] = "Research-only recommendation. Not an order. Not a trade."
EXECUTE_ACTION_PRIMARY: Final[str] = "Export ticket (PDF)"
EXECUTE_ACTION_SECONDARY: Final[str] = "Save to journal as researched"
EXECUTE_ACTION_TERTIARY: Final[str] = "Return to Opportunity"
BASKET_NOTIONAL_DISCLAIMER: Final[str] = "Notional. Not realized returns."
QUALITATIVE_BOUNDED_WARNING: Final[str] = "Company-source synthesis only. No external narrative contrast in v1.0. No moat interpretation."
QUALITATIVE_UNAVAILABLE: Final[str] = "Qualitative overlay unavailable for this ticker. Deterministic scores above are complete without it."
MICROSTRUCTURE_UNAVAILABLE_V1: Final[str] = "Microstructure overlay unavailable in v1. Live in v1.1 when order-book data is integrated."
LIVE_SNAPSHOT_BANNER_TEMPLATE: Final[str] = "Monitoring against snapshot from {date} ({days_ago} days ago). Not live."
RADAR_SORT_REMINDER: Final[str] = "Sort: Data Confidence gate → Break Risk bucket → Opportunity rank → freshness tiebreak."
FIXTURE_WATERMARK_FORMAT: Final[str] = "Reading snapshot {snapshot_id} · {provider}-backed"
KILL_SWITCH_WEEKLY_BANNER_TEMPLATE: Final[str] = "Kill-switch active. Weekly drawdown {pct}%. Decision recording paused until review."
EXECUTION_ADVISORY_GREEN: Final[str] = "Entry conditions · GREEN"
EXECUTION_ADVISORY_YELLOW_TEMPLATE: Final[str] = "Entry conditions · YELLOW — {reasons}. This is an advisory. The ticket can still be generated."
EXECUTION_ADVISORY_RED_TEMPLATE: Final[str] = "Entry conditions · RED — conditions advise deferring research entry. Reasons: {reasons}. The ticket can still be generated."
HOME_VERDICT_TACTICAL_NORMAL: Final[str] = "Tactical research-ready. Data is fresh. {N} tickers in your universe pass the Data Confidence gate. {M} event clusters are active this week."
HOME_VERDICT_TACTICAL_DEGRADED: Final[str] = "Tactical degraded. Snapshot is {days} days old. {N} tickers currently fail the Data Confidence gate. Consider waiting for fresh data before acting on Radar rankings."
HOME_VERDICT_RESEARCH_ONLY: Final[str] = "Research-only mode. Snapshot is {days} days old. Acting on Radar rankings is not advised — review historical analysis instead."
HOME_DELTA_NO_PRIOR_SNAPSHOT: Final[str] = "This is the current snapshot. Comparisons will appear once two or more snapshots are captured."
HOME_DELTA_NO_BASKETS: Final[str] = "No baskets defined yet. Create baskets in Basket Lab to track drift."
HOME_DELTA_NO_THESES: Final[str] = "No open theses. Add a thesis from the Opportunity page to enable event-correlation tracking."
RADAR_TITLE: Final[str] = "Radar"
RADAR_SUBTITLE_FORMAT: Final[str] = "Reading snapshot {snapshot_id}. Sort is gated, not blended."
RADAR_EMPTY_STATE_REASON: Final[str] = "All candidates fail the active filters"
RADAR_EMPTY_STATE_GUIDANCE: Final[str] = "Relax the gate, broaden Break Risk buckets, or check the gated-out list below."
RADAR_BELOW_GATE_CHIP: Final[str] = "Below gate"
RADAR_FILTER_DC_FLOOR: Final[str] = "DC Floor"
RADAR_FILTER_BR_BUCKETS: Final[str] = "Break Risk buckets"
RADAR_FILTER_SECTOR: Final[str] = "Sector"
RADAR_FILTER_FRESHNESS: Final[str] = "Max snapshot age (days)"
RADAR_TOGGLE_SHOW_GATED_OUT: Final[str] = "Show gated-out candidates"
RADAR_EXPORT_BUTTON: Final[str] = "Export filtered list (CSV)"

ALL_LOCKED_STRINGS: Final[frozenset[str]] = frozenset([
    RESEARCH_ONLY_BANNER,
    COMPLIANCE_BANNER_SECOND_LINE,
    EXECUTE_SUBTITLE,
    EXECUTE_ACTION_PRIMARY,
    EXECUTE_ACTION_SECONDARY,
    EXECUTE_ACTION_TERTIARY,
    BASKET_NOTIONAL_DISCLAIMER,
    QUALITATIVE_BOUNDED_WARNING,
    QUALITATIVE_UNAVAILABLE,
    MICROSTRUCTURE_UNAVAILABLE_V1,
    LIVE_SNAPSHOT_BANNER_TEMPLATE,
    RADAR_SORT_REMINDER,
    FIXTURE_WATERMARK_FORMAT,
    KILL_SWITCH_WEEKLY_BANNER_TEMPLATE,
    EXECUTION_ADVISORY_GREEN,
    EXECUTION_ADVISORY_YELLOW_TEMPLATE,
    EXECUTION_ADVISORY_RED_TEMPLATE,
    HOME_VERDICT_TACTICAL_NORMAL,
    HOME_VERDICT_TACTICAL_DEGRADED,
    HOME_VERDICT_RESEARCH_ONLY,
    HOME_DELTA_NO_PRIOR_SNAPSHOT,
    HOME_DELTA_NO_BASKETS,
    HOME_DELTA_NO_THESES,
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
])

