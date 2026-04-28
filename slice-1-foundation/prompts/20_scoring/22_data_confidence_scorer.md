### PROMPT SCORE-22-data-confidence — Data Confidence scorer (the gatekeeper)

Model:        claude-opus-4-7
Role:         Executor
Depends on:   SCORE-20-opportunity
Produces:     scoring/data_confidence.py

--- SYSTEM ---
You are implementing the Data Confidence scorer — the gatekeeper. Radar sorts first on this score. Low Data Confidence = the facts we are reading may be wrong or stale = no trustworthy thesis can be built. This scorer is architecturally load-bearing: if it scores a stale or incomplete bundle as high-confidence, Radar surfaces bad candidates and the whole product is a lie.

Absolute boundaries:

1. **Reads freshness and source metadata directly.** This scorer cares about *how we know things*, not the things themselves. It reads `bundle.freshness: dict[str, datetime]` and `bundle.sources: dict[str, str]` and the block-level freshness per sub-block.
2. **Strict on staleness.** Beyond the configured threshold, Data Confidence is capped — confidence cannot be restored by cross-source agreement if the data is simply old.
3. **Higher score = more trustworthy.** Same direction as Opportunity.
4. **Persona-insensitive by default.** Facts are facts; persona does not change how trustworthy they are. But the persona weight table is still emitted for interface symmetry (with all weights = 1.0 across personas).

--- USER ---
Produce the Data Confidence scorer.

### scoring/data_confidence.py

Rules (each `_rule_<n>(bundle, weights, now) -> list[Driver]`):

1. **Freshness per block** — for each of fundamentals, price_action, valuation, quality blocks, compute age. If < 2 days, driver "Recent data on [block]" weight +4. If 2-7 days, 0. If > 7 days, negative weight scaled. If > 30 days, driver "Data stale on [block]" weight -12.

2. **Completeness** — count how many fields in the bundle have non-None values. If > 90%, driver "High completeness" +6. If 60-90%, +0. If < 60%, driver "Sparse feature bundle" -8. If < 40%, driver "Insufficient feature coverage" -15 and this alone triggers `status = UNAVAILABLE`.

3. **Source reliability** — for each source in `bundle.sources`, classify via a module-level constant `SOURCE_TIERS: Final[dict[str, Literal["tier_1", "tier_2", "tier_3"]]]`. Tier 1 sources include "company_10k", "company_10q", "company_ir" (primary filings). Tier 2 include "consensus_estimate", "sector_peer_data". Tier 3 is "third_party_aggregator". Weight contribution: tier_1 = +3 per source, tier_2 = 0, tier_3 = -2 per source. Total clamped to [-8, +12].

4. **Cross-source agreement** — if two or more sources cover the same block and their values (e.g. revenue estimates) agree within tolerance, driver "Cross-source agreement" +5. If they disagree materially, driver "Source disagreement" -7. In v1 with fixture data, this can be implemented as a simple check on the presence of multiple sources for a block.

5. **Recent filing bonus** — if there is a 10-Q or 10-K in sources captured within the last 45 days, driver "Recent filing coverage" +4.

Aggregation:
- Base value 50.
- `value = clamp(50 + sum(driver weights), 0, 100)`.
- If any rule returned an UNAVAILABLE trigger, short-circuit to `ScoreComponent(value=0, status=UNAVAILABLE, ...)`.
- If overall age of the bundle (min of all freshness datetimes) > staleness threshold (from `core/freshness.py`), cap value at 40 regardless of sources — stale data cannot be high-confidence.

Module-level constants:
- `SOURCE_TIERS` as described above — make the tier assignments explicit and auditable.
- `FILING_RECENCY_BONUS_DAYS: Final[int] = 45`.
- `STALE_CAP_VALUE: Final[float] = 40.0`.

`DATA_CONFIDENCE_WEIGHTS_BY_PERSONA` emitted for symmetry but all weights 1.0.

Public API:
- `class DataConfidenceScorer` with `score(bundle, persona, now: datetime | None = None) -> ScoreComponent`.
- Module-level singleton.

Spec reference:

#### Streamlit Plan §5 — Deterministic scoring integration plan
{{pdf.streamlit_plan.5}}

--- SUCCESS CRITERIA ---
- Five rules.
- `SOURCE_TIERS` explicit.
- Stale cap enforced (value cannot exceed 40 when bundle age > threshold).
- UNAVAILABLE short-circuit on extreme sparseness.
- No imports from Opportunity, Break Risk.

--- FAILURE HANDLING ---
- Data Confidence values that are high on stale bundles → remediate.
- Missing the stale cap logic → remediate.
