import json
import functools
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict

from pydantic import ValidationError

from core.contracts import IProvider
from core.payloads import FeatureBundle
from .schemas import (
    UniverseEntry, PersonaEntry, FeatureBundleEntry,
    QualitativeSynthesisEntry, ForwardReturnEntry,
    BenchmarkEntry
)

class FixtureValidationError(Exception):
    """Raised when a JSON fixture file violates its Pydantic schema."""

def _get_fixture_path(filename: str) -> Path:
    base = Path(__file__).resolve().parent.parent / "fixtures"
    return base / filename

def _load_json(filename: str):
    p = _get_fixture_path(filename)
    if not p.exists():
        return None
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)

@functools.lru_cache(maxsize=1)
def load_universe() -> List[UniverseEntry]:
    data = _load_json("universe.json")
    if data is None:
        return []
    try:
        return [UniverseEntry(**x) for x in data]
    except ValidationError as e:
        raise FixtureValidationError(f"Schema violation in universe.json: {e}")

@functools.lru_cache(maxsize=1)
def load_persona_registry() -> Dict[str, PersonaEntry]:
    data = _load_json("personas.json")
    if data is None:
        return {}
    try:
        return {x["id"]: PersonaEntry(**x) for x in data}
    except ValidationError as e:
        raise FixtureValidationError(f"Schema violation in personas.json: {e}")

@functools.lru_cache(maxsize=128)
def load_feature_bundle(ticker: str, snapshot_id: str) -> FeatureBundle:
    p = Path(__file__).resolve().parent.parent / "fixtures" / "market_snapshots" / snapshot_id / "feature_bundles" / f"{ticker.upper()}.json"
    if not p.exists():
        raise FixtureValidationError(f"Missing feature bundle fixture for {ticker} at {snapshot_id}")
    
    with open(p, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    try:
        from core.payloads import FundamentalsBlock, PriceActionBlock, ValuationBlock, QualityBlock
        entry = FeatureBundleEntry(**data)
        
        freshness_map = {k: datetime.fromisoformat(v) for k, v in entry.freshness.items()}
        
        f_block = FundamentalsBlock(**entry.fundamentals.model_dump()) if entry.fundamentals else FundamentalsBlock(None, None, None, None, None, None)
        pa_block = PriceActionBlock(**entry.price_action.model_dump()) if entry.price_action else PriceActionBlock(None, None, None, None, None)
        v_block = ValuationBlock(**entry.valuation.model_dump()) if entry.valuation else ValuationBlock(None, None, None, None, None)
        q_block = QualityBlock(**entry.quality.model_dump()) if entry.quality else QualityBlock(None, None, None, None)
        
        return FeatureBundle(
            ticker=entry.ticker,
            snapshot_id=entry.snapshot_id,
            captured_at=datetime.fromisoformat(entry.captured_at),
            fundamentals=f_block,
            price_action=pa_block,
            valuation=v_block,
            quality=q_block,
            freshness=freshness_map,
            sources=entry.sources
        )
    except ValidationError as e:
        raise FixtureValidationError(f"Schema violation in {ticker}.json: {e}")

@functools.lru_cache(maxsize=128)
def load_qualitative_synthesis(ticker: str) -> Optional[QualitativeSynthesisEntry]:
    data = _load_json("qualitative.json")
    if not data:
        return None
    row = next((x for x in data if x.get("ticker") == ticker), None)
    if not row:
        return None
    try:
        return QualitativeSynthesisEntry(**row)
    except ValidationError as e:
        raise FixtureValidationError(f"Schema violation in qualitative.json: {e}")

@functools.lru_cache(maxsize=128)
def load_forward_returns(ticker: str) -> List[ForwardReturnEntry]:
    data = _load_json("forward_returns.json")
    if not data:
        return []
    try:
        return [ForwardReturnEntry(**x) for x in data if x.get("ticker") == ticker]
    except ValidationError as e:
        raise FixtureValidationError(f"Schema violation in forward_returns.json: {e}")

@functools.lru_cache(maxsize=1)
def load_benchmark(series_id: str = "spy") -> List[BenchmarkEntry]:
    data = _load_json("benchmark.json")
    if not data:
        return []
    try:
        return [BenchmarkEntry(**x) for x in data if x.get("series_id") == series_id]
    except ValidationError as e:
        raise FixtureValidationError(f"Schema violation in benchmark.json: {e}")

class FixtureProvider(IProvider):
    """Implementation of IProvider utilizing JSON fixtures."""
    def fetch_feature_bundle(self, ticker: str, snapshot_id: str) -> FeatureBundle:
        return load_feature_bundle(ticker, snapshot_id)

    def fetch_universe(self) -> List[str]:
        return [u.ticker for u in load_universe()]
