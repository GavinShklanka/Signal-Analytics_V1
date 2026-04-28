from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Any, Protocol

from core.payloads import FeatureBundle
from core.personas import Persona

class IProvider(Protocol):
    def get_feature_bundle(self, ticker: str, snapshot_id: str) -> FeatureBundle:
        ...

    def list_universe(self) -> list[str]:
        ...

    def provider_status(self) -> Literal["ok", "degraded", "unavailable"]:
        ...

@dataclass(frozen=True)
class QualitativeSynthesis:
    synthesis_markdown: str
    bounded_warning: str = field(
        default="Company-source only. No external narrative contrast. No moat interpretation."
    )

@dataclass(frozen=True)
class OverlayUnavailable:
    reason: str

class IQualitativeOverlay(Protocol):
    def synthesize(
        self, ticker: str, company_sources: Any, persona: Persona
    ) -> QualitativeSynthesis | OverlayUnavailable:
        ...
