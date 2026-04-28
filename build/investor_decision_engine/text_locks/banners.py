from datetime import date
from typing import Optional

from .locks import (
    COMPLIANCE_BANNER_SECOND_LINE,
    KILL_SWITCH_WEEKLY_BANNER_TEMPLATE,
    LIVE_SNAPSHOT_BANNER_TEMPLATE,
    RESEARCH_ONLY_BANNER,
)

def research_only_banner_text() -> str:
    return RESEARCH_ONLY_BANNER

def compliance_banner_lines() -> tuple[str, str]:
    return (RESEARCH_ONLY_BANNER, COMPLIANCE_BANNER_SECOND_LINE)

def live_snapshot_banner(snapshot_date: date, now: date) -> str:
    days_ago = (now - snapshot_date).days
    return LIVE_SNAPSHOT_BANNER_TEMPLATE.format(
        date=snapshot_date.isoformat(), 
        days_ago=days_ago
    )

def kill_switch_banner(weekly_drawdown_pct: float) -> Optional[str]:
    # Hardcoded condition logic based on product requirements. Using arbitary trigger threshold here implicitly as required by the helper structure (e.g. 5.0) 
    # but the string formatting is verbatim.
    if weekly_drawdown_pct >= 5.0:
        return KILL_SWITCH_WEEKLY_BANNER_TEMPLATE.format(pct=weekly_drawdown_pct)
    return None
