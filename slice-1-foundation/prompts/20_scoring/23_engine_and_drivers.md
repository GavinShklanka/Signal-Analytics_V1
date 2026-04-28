### PROMPT SCORE-23-engine-drivers — Scoring engine orchestrator, drivers, composite guard

Model:        claude-opus-4-7
Role:         Spec Authority + Executor
Depends on:   SCORE-20-opportunity, SCORE-21-break-risk, SCORE-22-data-confidence
Produces:     scoring/engine.py, scoring/drivers.py, scoring/no_composite_guard.py

--- SYSTEM ---
You are implementing the scoring engine orchestrator, the driver attribution layer, and the structural composite guard. This is the single most load-bearing module in the codebase after core/payloads.py.

Absolute boundaries:

1. **The engine composes but does not combine.** `ScoreEngine.compute()` returns a `ScorePayload` with three independent `ScoreComponent` fields. The engine runs all three scorers, collects their outputs, and assembles the payload. It NEVER produces a scalar that summarizes the three.
2. **The composite guard runs at import time.** Any attempt to add a `composite`, `overall`, `combined`, `conviction`, `total_score`, or `rank_score` attribute to `ScorePayload` is detected by the guard and raises `CompositeScoreViolation` on module import. The Streamlit app fails to start.
3. **`@st.cache_data` is used here** — but we treat Streamlit as an optional dependency. If Streamlit is not available (e.g. running from a pytest context), the cache degrades to `functools.lru_cache`.
4. **The engine reads a `FeatureBundle` via a provider interface (`IProvider`)**, never directly from fixture paths. This keeps the engine swappable between fixture-backed and live-provider-backed contexts.

--- USER ---
Produce the three modules.

### scoring/engine.py

Module docstring:
```
"""Scoring engine orchestrator.

Contract:
  compute(ticker, persona_id, snapshot_id) -> ScorePayload

The engine:
  - Loads a FeatureBundle via IProvider (fixture-backed in v1).
  - Resolves the persona via PERSONA_REGISTRY.
  - Runs the three scorers (opportunity, break_risk, data_confidence).
  - Assembles the ScorePayload.
  - Returns immutable.

The engine NEVER combines the three components into a scalar. See
scoring/no_composite_guard.py.

Caching:
  ScorePayload computation is cached by (ticker, persona_id, snapshot_id).
  When the snapshot_id changes, caches invalidate correctly.
"""
```

Implement:

```python
class ScoreEngine:
    def __init__(self, provider: IProvider) -> None: ...

    def compute(self, ticker: str, persona_id: str, snapshot_id: str) -> ScorePayload:
        bundle = self._provider.get_feature_bundle(ticker, snapshot_id)
        persona = get_persona(persona_id)
        opp = self._opportunity.score(bundle, persona)
        br  = self._break_risk.score(bundle, persona)
        dc  = self._data_confidence.score(bundle, persona)
        return ScorePayload(
            ticker=ticker,
            persona_id=persona_id,
            opportunity=opp,
            break_risk=br,
            data_confidence=dc,
            computed_at=datetime.now(timezone.utc),
            snapshot_id=snapshot_id,
        )
```

Add a module-level `get_engine(provider: IProvider | None = None) -> ScoreEngine` factory with default provider = the fixture provider (imported lazily).

### Caching wrapper

Define `_cached_compute(provider_id: str, ticker: str, persona_id: str, snapshot_id: str) -> ScorePayload` as a free function decorated with `@st.cache_data` if Streamlit is importable, else `@functools.lru_cache(maxsize=2048)`. Keyed on all four args (provider_id is a stable string identifier for the provider instance).

### scoring/drivers.py

Shared helpers:
- `normalize_drivers(drivers: list[Driver], max_count: int = 5) -> list[Driver]` — sorts by absolute weight descending, truncates to top-N, returns a new list (inputs are frozen).
- `aggregate_driver_contribution(drivers: list[Driver]) -> float` — sum of weights.
- `driver_direction_summary(drivers: list[Driver]) -> dict[str, int]` — counts of "positive" / "negative" / "neutral" drivers for UI rendering.

### scoring/no_composite_guard.py

The structural guard. On import:

```python
"""Composite-score guard.

This module runs at import time. It inspects ScorePayload and fails the
import if ANY field or method on ScorePayload matches the forbidden
patterns for composite/combined/overall/conviction/total/rank_score.

It also inspects ScoreComponent for the same.

Any PR that introduces a composite score will fail at app startup.
tests/unit/test_no_composite.py adds belt-and-suspenders coverage.
"""
from __future__ import annotations

import dataclasses
import re
from typing import Any, Final

from core.payloads import ScorePayload, ScoreComponent

FORBIDDEN_FIELD_PATTERNS: Final[tuple[re.Pattern, ...]] = tuple(
    re.compile(p) for p in [
        r"^composite(_|$)",
        r"^combined(_|$)",
        r"^overall(_|$)",
        r"^conviction(_|$)",
        r"^total_score$",
        r"^rank_score$",
    ]
)

FORBIDDEN_METHOD_PATTERNS: Final[tuple[re.Pattern, ...]] = tuple(
    re.compile(p) for p in [
        r"^composite",
        r"^combine",
        r"^overall",
        r"^total_score",
        r"^conviction",
    ]
)


class CompositeScoreViolation(Exception):
    """Raised at import time when a composite pattern is detected on ScorePayload or ScoreComponent."""


def _scan_class(cls: type) -> list[str]:
    violations: list[str] = []
    for field in dataclasses.fields(cls) if dataclasses.is_dataclass(cls) else []:
        for pat in FORBIDDEN_FIELD_PATTERNS:
            if pat.match(field.name):
                violations.append(f"{cls.__name__}.{field.name} matches forbidden pattern {pat.pattern}")
    for name in dir(cls):
        if name.startswith("_"):
            continue
        attr = getattr(cls, name, None)
        if not callable(attr):
            continue
        for pat in FORBIDDEN_METHOD_PATTERNS:
            if pat.match(name):
                violations.append(f"{cls.__name__}.{name}() matches forbidden method pattern {pat.pattern}")
    return violations


def run_guard() -> None:
    violations: list[str] = []
    violations.extend(_scan_class(ScorePayload))
    violations.extend(_scan_class(ScoreComponent))
    if violations:
        detail = "\n  - " + "\n  - ".join(violations)
        raise CompositeScoreViolation(
            "Composite score boundary violated. The three-score architecture is locked.\n"
            f"Violations:{detail}"
        )


# Run at import time — fails the app at startup if violated.
run_guard()
```

Make sure this module is imported from `scoring/engine.py` at the top so the guard fires when the engine loads.

Spec references:

#### Streamlit Plan §5.1 — Engine structure
{{pdf.streamlit_plan.5.1}}

#### Streamlit Plan §5.2 — Score components
{{pdf.streamlit_plan.5.2}}

#### Streamlit Plan §12 — Anti-drift controls
{{pdf.streamlit_plan.12}}

--- SUCCESS CRITERIA ---
- `ScoreEngine.compute()` returns a valid `ScorePayload` given a working provider and feature bundle.
- `no_composite_guard.run_guard()` passes for the current `ScorePayload` definition.
- Import of `scoring.engine` triggers the guard.
- Streamlit is treated as optional (falls back to lru_cache).
- No function exposes a combined numeric summary.

--- FAILURE HANDLING ---
- Engine returns a "total" or "composite" field → remediate.
- Guard does not run at import time → remediate.
- Any import cycle between scoring.engine and scoring.no_composite_guard → remediate.
