from datetime import datetime
from typing import Literal, Dict

from pydantic import BaseModel, ConfigDict

class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)

class UniverseEntry(StrictModel):
    ticker: str
    name: str
    sector: str
    sub_industry: str
    exchange: str

class PersonaEntry(StrictModel):
    id: str
    display_name: str
    description: str
    weight_profile: Dict[str, float]
    cadence_preference: Literal["daily", "weekly", "biweekly", "monthly"]

class FundamentalsBlockEntry(StrictModel):
    revenue_ttm: float | None = None
    revenue_growth_yoy: float | None = None
    gross_margin: float | None = None
    op_margin: float | None = None
    fcf_ttm: float | None = None
    net_debt_to_ebitda: float | None = None

class PriceActionBlockEntry(StrictModel):
    close: float | None = None
    pct_change_1m: float | None = None
    pct_change_6m: float | None = None
    relative_strength: float | None = None
    atr: float | None = None

class ValuationBlockEntry(StrictModel):
    pe: float | None = None
    ev_ebitda: float | None = None
    ps: float | None = None
    pb: float | None = None
    peg: float | None = None

class QualityBlockEntry(StrictModel):
    roic: float | None = None
    gross_margin_stability: float | None = None
    fcf_conversion: float | None = None
    revenue_concentration: float | None = None

class FeatureBundleEntry(StrictModel):
    ticker: str
    snapshot_id: str
    captured_at: str
    fundamentals: FundamentalsBlockEntry | None = None
    price_action: PriceActionBlockEntry | None = None
    valuation: ValuationBlockEntry | None = None
    quality: QualityBlockEntry | None = None
    freshness: Dict[str, str]
    sources: Dict[str, str]

class QualitativeSynthesisEntry(StrictModel):
    ticker: str
    summary_thesis: str
    key_catalysts: list[str]
    risk_factors: list[str]
    notes: str | None = None

class ForwardReturnEntry(StrictModel):
    ticker: str
    horizon_days: int
    return_pct: float

class BenchmarkEntry(StrictModel):
    series_id: str
    date: str
    value: float

class IntradayCalendarEntry(StrictModel):
    date: str
    is_market_open: bool
    is_early_close: bool | None = None

class EventEntry(StrictModel):
    ticker: str
    event_type: str
    event_date: str
    headline: str
