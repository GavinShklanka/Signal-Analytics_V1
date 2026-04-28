from typing import Final

ALLOWED_CLAIMS: Final[list[str]] = [
    "Research-only decision-support",
    "Deterministic scoring and bounded qualitative overlay",
    "Benchmark-aware internal validation",
    "Recommendation tickets, not execution",
    "Auditable workflow",
    "Personal validation mode — proof-of-concept testing on self-funded account",
]

FORBIDDEN_CLAIMS: Final[list[str]] = [
    "AI picks stocks",
    "we manage money",
    "we beat the market",
    "AI conviction engine",
    "buy/sell AI",
    "real-time intelligence",     # unless genuinely supported; v1 does not qualify
    "PM/advisory",
    "hedge fund",
    "RIA",
    "registered advisor",
    "guaranteed returns",
    "consistent alpha",
    "proven edge",
]
