from typing import Final

# Basket Lab fund/ETF boundary
BASKET_LAB_FORBIDDEN: Final[list[str]] = [
    "ETF", "Exchange Traded Fund", "fund units", "share class",
    "units sold", "NAV", "net asset value", "pooled capital",
    "capital pool", "mini fund", "internal ETF", "unregistered ETF",
    "subscription", "redemption", "investor enrollment",
]

# HFT-adjacent execution boundary
HFT_FORBIDDEN: Final[list[str]] = [
    "order routing", "automated execution", "colocation",
    "exchange connectivity", "direct market access", "smart order",
    "submit order", "place order", "fill preview", "market-making engine",
]

# Score composite boundary
COMPOSITE_FORBIDDEN: Final[list[str]] = [
    "composite_score", "combined_score", "overall_score",
    "conviction_score", "basket_score", "microstructure_score",
    "execution_score", "total_score", "rank_score",
]

ALL_FORBIDDEN: Final[list[str]] = (
    BASKET_LAB_FORBIDDEN + HFT_FORBIDDEN + COMPOSITE_FORBIDDEN
)

# Files where forbidden terms may appear as test fixtures or forbidden-list declarations
ALLOWED_CONTEXTS: Final[list[str]] = [
    "tests/unit/test_public_claims_lock.py",
    "tests/unit/test_no_composite.py",
    "tests/unit/test_hft_adjacent_boundary.py",
    "tests/unit/test_no_pool.py",
    "text_locks/public_claims_lock.py",
    "text_locks/forbidden_terms.py",
    "scoring/no_composite_guard.py",
]
