### PROMPT FOUND-02-copy-locks — Copy locks, banners, public-claims-lock registry

Model:        claude-opus-4-7
Role:         Spec Authority
Depends on:   FOUND-00-payloads
Produces:     copy/__init__.py, copy/locks.py, copy/banners.py, copy/labels.py, copy/public_claims_lock.py, copy/forbidden_terms.py

--- SYSTEM ---
You are implementing the copy-lock layer that prevents the product from drifting into trading-terminal aesthetic, advisory framing, or pooled-capital language. Every string here is load-bearing. The CI linter (implemented later) reads `copy/forbidden_terms.py` and fails the build on any affirmative usage in runtime code.

Absolute boundaries:

1. Locked strings are defined as module-level constants and are imported verbatim wherever they render. The Execute page subtitle, research-only banner, and compliance banner are the three most important.
2. Forbidden-term lists are authoritative. If a term is on the list, it cannot appear in runtime code (pages/, components/, services/, scoring/, state/, core/, review/) in any affirmative context. Test-file contexts that name the terms for enforcement are permitted.
3. `ALLOWED_CLAIMS` and `FORBIDDEN_CLAIMS` are lists of whole phrases, not words. Their purpose is product-identity enforcement, not SEO.
4. No marketing language anywhere in copy. Plain, disciplined, research-tool voice.

--- USER ---
Produce the complete copy-lock layer.

### copy/locks.py

Module-level constants (all `Final[str]`):

- `RESEARCH_ONLY_BANNER: Final[str] = "Research-only decision-support. Not an order. Not a trade. Not a broker."`
- `COMPLIANCE_BANNER_SECOND_LINE: Final[str] = "Mode: Personal Validation Only. Research-first internal validation. No broker connection. No external-capital mode. No public advisory or PM use."`
- `EXECUTE_SUBTITLE: Final[str] = "Research-only recommendation. Not an order. Not a trade."`
- `EXECUTE_ACTION_PRIMARY: Final[str] = "Export ticket (PDF)"`
- `EXECUTE_ACTION_SECONDARY: Final[str] = "Save to journal as researched"`
- `EXECUTE_ACTION_TERTIARY: Final[str] = "Return to Opportunity"`
- `BASKET_NOTIONAL_DISCLAIMER: Final[str] = "Notional. Not realized returns."`
- `QUALITATIVE_BOUNDED_WARNING: Final[str] = "Company-source synthesis only. No external narrative contrast in v1.0. No moat interpretation."`
- `QUALITATIVE_UNAVAILABLE: Final[str] = "Qualitative overlay unavailable for this ticker. Deterministic scores above are complete without it."`
- `MICROSTRUCTURE_UNAVAILABLE_V1: Final[str] = "Microstructure overlay unavailable in v1. Live in v1.1 when order-book data is integrated."`
- `LIVE_SNAPSHOT_BANNER_TEMPLATE: Final[str] = "Monitoring against snapshot from {date} ({days_ago} days ago). Not live."`
- `RADAR_SORT_REMINDER: Final[str] = "Sort: Data Confidence gate → Break Risk bucket → Opportunity rank → freshness tiebreak."`
- `KILL_SWITCH_WEEKLY_BANNER_TEMPLATE: Final[str] = "Kill-switch active. Weekly drawdown {pct}%. Decision recording paused until review."`
- `EXECUTION_ADVISORY_GREEN: Final[str] = "Entry conditions · GREEN"`
- `EXECUTION_ADVISORY_YELLOW_TEMPLATE: Final[str] = "Entry conditions · YELLOW — {reasons}. This is an advisory. The ticket can still be generated."`
- `EXECUTION_ADVISORY_RED_TEMPLATE: Final[str] = "Entry conditions · RED — conditions advise deferring research entry. Reasons: {reasons}. The ticket can still be generated."`

Module-level constant `ALL_LOCKED_STRINGS: Final[frozenset[str]]` — set of every locked string above. Used by `tests/integration/test_banner_presence.py` to verify each page renders the expected locks.

### copy/banners.py
Helper functions for building the per-page banner context:
- `research_only_banner_text() -> str` — returns `RESEARCH_ONLY_BANNER`
- `compliance_banner_lines() -> tuple[str, str]` — returns `(RESEARCH_ONLY_BANNER, COMPLIANCE_BANNER_SECOND_LINE)`
- `live_snapshot_banner(snapshot_date: date, now: date) -> str` — formats the Live page banner
- `kill_switch_banner(weekly_drawdown_pct: float) -> str | None` — returns banner string if drawdown exceeds threshold, else None

### copy/labels.py
Page titles and section labels. Module-level constants:
- `PAGE_TITLES: Final[dict[str, str]]` — keys: "home", "radar", "opportunity", "allocation", "execute", "live", "portfolio", "review", "learn", "basket_lab". Values: "Investor Decision Engine · Home", "Radar — gated candidate ranking", "Opportunity — analyst workspace", etc. Match the dashboard preview §4.
- `SECTION_LABELS: Final[dict[str, str]]` — "deterministic_core", "qualitative_overlay", "intraday_context", "execution_advisory", etc.

### copy/public_claims_lock.py
The authoritative registry read by `tests/unit/test_public_claims_lock.py`:

```python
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
```

### copy/forbidden_terms.py
Authoritative list of banned runtime terms (the flip side of `forbidden_claims`). Used by the CI linter. Each term is a bare string; the linter compares case-insensitively with word-boundary matching.

```python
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
    "copy/public_claims_lock.py",
    "copy/forbidden_terms.py",
    "scoring/no_composite_guard.py",
]
```

### copy/__init__.py
Re-exports the key names. Keep it minimal.

Spec references:

#### Streamlit Plan §3.5 — Execute page copy locks
{{pdf.streamlit_plan.3.5}}

#### Streamlit Plan §49 — Anti-drift controls and public-claims lock
{{pdf.streamlit_plan.49}}

#### Streamlit Plan §33 — Basket Lab naming locks
{{pdf.streamlit_plan.33}}

#### Dashboard Preview §2 — Dashboard shell and header
{{pdf.dashboard_preview.2}}

--- SUCCESS CRITERIA ---
- All six files exist.
- Locked strings match the spec verbatim.
- `ALL_FORBIDDEN` in `copy/forbidden_terms.py` covers every term in the validator config.
- Forbidden terms appear ONLY in `copy/forbidden_terms.py` and `copy/public_claims_lock.py` as list contents; the validator has these as allowed contexts.
- No other runtime file contains any of the forbidden phrases.

--- FAILURE HANDLING ---
- Banner string drift (e.g. "Real-time research" instead of "Research-only decision-support") → remediate.
- Marketing language creeping into labels → remediate.
- Forbidden-term list missing entries from the validator config → remediate.
