import yaml
from pathlib import Path
from dataclasses import dataclass
from typing import Final, Dict

@dataclass(frozen=True)
class OpportunityWeights:
    growth_weight: float
    margin_weight: float
    valuation_weight: float
    quality_weight: float
    relative_strength_weight: float

def _load_weights() -> Dict[str, OpportunityWeights]:
    path = Path(__file__).resolve().parent / "opportunity_weights.yaml"
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
        
    return {
        persona: OpportunityWeights(**weights)
        for persona, weights in data.items()
    }

OPPORTUNITY_WEIGHTS_BY_PERSONA: Final[Dict[str, OpportunityWeights]] = _load_weights()
