"""Composite-score guard.

This module runs at import time. It inspects ScorePayload and fails the
import if ANY field or method on ScorePayload matches the forbidden
patterns for composite/combined/overall/conviction/total/rank_score.

It also inspects ScoreComponent for the same.

Any PR that introduces a composite score will fail at app startup.
"""
from __future__ import annotations

import dataclasses
import re
from typing import Any, Final, TypeVar, Callable, cast
from functools import wraps

from core.payloads import ScorePayload, ScoreComponent

FORBIDDEN_FIELD_PATTERNS: Final[tuple[re.Pattern, ...]] = tuple(
    re.compile(p, re.IGNORECASE) for p in [
        r"^composite(_|$)",
        r"^combined(_|$)",
        r"^overall(_|$)",
        r"^conviction(_|$)",
        r"^total_score$",
        r"^rank_score$",
    ]
)

FORBIDDEN_METHOD_PATTERNS: Final[tuple[re.Pattern, ...]] = tuple(
    re.compile(p, re.IGNORECASE) for p in [
        r"^composite",
        r"^combine",
        r"^overall",
        r"^total_score",
        r"^conviction",
    ]
)


class CompositeScoreLockViolation(Exception):
    """Raised at import time or runtime when a composite pattern is detected."""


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


def assert_no_composite(payload: ScorePayload | Any) -> None:
    violations: list[str] = []
    
    # Check fields dynamically on the payload object
    for name in dir(payload):
        if name.startswith("_"):
            continue
        for filter_pat in FORBIDDEN_FIELD_PATTERNS:
            if filter_pat.match(name):
                violations.append(f"field {name} matches forbidden pattern {filter_pat.pattern}")
    
    if violations:
        detail = "\n  - " + "\n  - ".join(violations)
        raise CompositeScoreLockViolation(
            "Composite score boundary violated. The three-score architecture is locked.\n"
            f"Violations:{detail}"
        )


def run_guard() -> None:
    violations: list[str] = []
    violations.extend(_scan_class(ScorePayload))
    violations.extend(_scan_class(ScoreComponent))
    if violations:
        detail = "\n  - " + "\n  - ".join(violations)
        raise CompositeScoreLockViolation(
            "Composite score boundary violated. The three-score architecture is locked.\n"
            f"Violations:{detail}"
        )


# Run at import time
run_guard()


F = TypeVar('F', bound=Callable[..., Any])

def no_composite_return(func: F) -> F:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        payload = func(*args, **kwargs)
        assert_no_composite(payload)
        return payload
    return cast(F, wrapper)
