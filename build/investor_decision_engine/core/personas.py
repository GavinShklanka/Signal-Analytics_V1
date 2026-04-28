from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

@dataclass(frozen=True)
class Persona:
    id: str
    display_name: str
    description: str
    weight_profile: dict[str, float]
    cadence_preference: Literal["daily", "weekly", "biweekly", "monthly"]

PERSONA_REGISTRY: dict[str, Persona] = {
    "gavin": Persona(
        id="gavin",
        display_name="Gavin (Tactical)",
        description="Tactical-first orientation; highly weights opportunity and requires frequent evaluation.",
        weight_profile={
            "opportunity": 1.2,
            "break_risk": 1.0,
            "data_confidence": 1.0,
        },
        cadence_preference="daily"
    ),
    "aidan": Persona(
        id="aidan",
        display_name="Aidan (Compounder)",
        description="Long-term compounder orientation; prioritizes resilient fundamentals and lower break risk.",
        weight_profile={
            "opportunity": 0.8,
            "break_risk": 1.5,
            "data_confidence": 1.2,
        },
        cadence_preference="monthly"
    ),
    "neutral": Persona(
        id="neutral",
        display_name="Neutral Baseline",
        description="Balanced baseline evaluation independent of tactical/long-term skew.",
        weight_profile={
            "opportunity": 1.0,
            "break_risk": 1.0,
            "data_confidence": 1.0,
        },
        cadence_preference="weekly"
    )
}

def get_persona(persona_id: str) -> Persona:
    """Returns the registered persona or throws an explicit KeyError."""
    if persona_id not in PERSONA_REGISTRY:
        known_ids = ", ".join(PERSONA_REGISTRY.keys())
        raise KeyError(f"Persona '{persona_id}' not found. Known personas are: {known_ids}")
    return PERSONA_REGISTRY[persona_id]
