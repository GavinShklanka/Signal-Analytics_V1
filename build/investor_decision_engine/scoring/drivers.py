"""Driver aggregation module."""
from __future__ import annotations

from dataclasses import dataclass
from core.payloads import ScorePayload, Driver

@dataclass(frozen=True)
class ScorerDriver:
    scorer_name: str
    name: str
    weight: float
    direction: str

@dataclass(frozen=True)
class DriverSummary:
    drivers: list[ScorerDriver]

def normalize_drivers(drivers: list[Driver], max_count: int = 5) -> list[Driver]:
    """Sorts by absolute weight descending, truncates to top-N, returns a new list."""
    sorted_drivers = sorted(drivers, key=lambda d: abs(d.weight), reverse=True)
    return sorted_drivers[:max_count]

def aggregate_driver_contribution(drivers: list[Driver]) -> float:
    """Sum of weights."""
    return sum(d.weight for d in drivers)

def driver_direction_summary(drivers: list[Driver]) -> dict[str, int]:
    """Counts of positive/negative/neutral drivers."""
    counts = {"positive": 0, "negative": 0, "neutral": 0}
    for d in drivers:
        if d.direction in counts:
            counts[d.direction] += 1
    return counts

def aggregate_drivers(payload: ScorePayload) -> DriverSummary:
    """Collects per-rule drivers from the three scorers."""
    all_drivers: list[ScorerDriver] = []
    
    def add_drivers(scorer_name: str, drivers: list[Driver]) -> None:
        for d in drivers:
            all_drivers.append(
                ScorerDriver(
                    scorer_name=scorer_name,
                    name=d.name,
                    weight=d.weight,
                    direction=d.direction
                )
            )

    add_drivers("opportunity", payload.opportunity.drivers)
    add_drivers("break_risk", payload.break_risk.drivers)
    add_drivers("data_confidence", payload.data_confidence.drivers)
    
    # Deduplicate by (scorer_name, name)
    seen: set[tuple[str, str]] = set()
    unique_drivers: list[ScorerDriver] = []
    for d in all_drivers:
        key = (d.scorer_name, d.name)
        if key not in seen:
            seen.add(key)
            unique_drivers.append(d)
            
    # Sort by absolute weight magnitude descending
    unique_drivers.sort(key=lambda d: abs(d.weight), reverse=True)
    
    return DriverSummary(drivers=unique_drivers)

def top_n_drivers(payload: ScorePayload, n: int = 5) -> list[ScorerDriver]:
    summary = aggregate_drivers(payload)
    return summary.drivers[:n]
