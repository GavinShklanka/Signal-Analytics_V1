# Spec context — streamlit_plan

Pre-extracted sections referenced by this slice's prompts. Dispatch reads these directly — no PDF parsing needed.


---

## § 12

```
12. Risks, drift points, and anti-drift controls

12.1 Drift: hidden composite score
Control: scoring/no_composite_guard.py with import-time assertions on forbidden attribute names.
tests/unit/test_no_composite.py locked in CI. Any PR that introduces a combined score fails the test before review.


12.2 Drift: live-data pretense
Control: Every data surface renders through components that require a FreshnessMeta argument. A component without
freshness context will not render. fixture_watermark is injected into every page footer by app.py . Streamlit’s
st.metric is forbidden at the lint level — replaced by components/metric_with_freshness.py .


12.3 Drift: qualitative overlay overreach
Controls:

    IQualitativeOverlay returns a structured QualitativeSynthesis with a fixed schema. No free-text blobs.

    components/qualitative_panel.py is the only place overlay content renders. It enforces the visual hierarchy (below
   scores, bounded container, collapse-capable).

    tests/unit/test_qualitative_boundary.py proves the overlay cannot mutate a ScorePayload .


12.4 Drift: Execute page trading-terminal aesthetic
Controls:

    copy/locks.py holds the Execute subtitle and action labels as frozen strings. A test asserts the page renders these
   strings literally.

   The page has no input widgets for order parameters. It renders a composed view only.

   PDF export is the primary action. No “submit.”


12.5 Drift: Radar blended rank
Control: pages/2_Radar.py imports score_trio and renders three separate visuals per row. There is no “rank” column
shown as a single number — rank is communicated by row order only. An integration test asserts no composite or
rank_score field appears on the Radar data frame.


12.6 Drift: Review sample-size dishonesty
Controls:

    review/walk_forward.py enforces a minimum-sample gate. Below the threshold, the page shows the “Insufficient
   sample” state, not a degenerate metric.

   Every metric displayed shows its sample size inline.


12.7 Drift: fixture rot
Controls:

   Pydantic validation at load time. Bad fixtures fail loudly.

   A fixtures/manifest.json lists expected tickers per snapshot. A startup check confirms all fixtures present and none
   orphaned.


12.8 Drift: scope creep inside Streamlit
The biggest drift risk is Streamlit’s own ease of use. It is tempting to keep adding charts, widgets, and tabs. Control:
Every page has a scope ceiling captured in a one-line comment at the top of its file. Anything beyond the ceiling requires
an explicit architecture note before code.


12.9 Drift: context sprawl in future model sessions
Your dump already identified this. The file tree above maps directly to the tiered loading strategy from your dump:

   UX work → load pages/ + components/ + copy/ .

   Scoring work → load core/ + scoring/ + data/ + fixtures/schemas.py .

   Qualitative work → load services/qualitative_*.py + fixtures/qualitative_synthesis/ +
    fixtures/company_sources/ .

   Review work → load review/ + state/journal.py + fixtures/forward_returns/ .

The repo should ship a CONTEXT_TIERS.md that documents these load sets so any future model session is scoped
correctly.

```


---

## § 16

```
16. Schema additions and new helper objects
Four helper objects, scoped tightly. Each carries a freshness stamp and an explicit status so degraded behavior is honest
at every page.


16.1 IntradayTacticalContext

 # core/payloads.py (addition)
 @dataclass(frozen=True)
 class IntradayTacticalContext:
      snapshot_id: str
      ticker: str | None      # None for market-wide context on Home
      captured_at: datetime
      session_phase: Literal["pre_market", "open", "mid_day", "close", "post_market"]
      event_window_state: Literal["clear", "pre_event", "event_live", "post_event"]
      event_description: str | None                    # e.g., "Earnings 2026-04-20 AMC"
      liquidity_regime: Literal["normal", "thin", "elevated"]
      volatility_regime: Literal["normal", "elevated", "contracted"]
      freshness: FreshnessMeta
      status: Literal["OK", "DEGRADED", "UNAVAILABLE"]


Purpose. Surface intraday, session, and event context as a label-only object. Drives visual chips on Home and Live, feeds
advisory inputs on Execute, informs review cadence on Allocation.

Relationship to ScorePayload . Adjacent, never input. The scoring engine does not read this object. Rendering layers
read both side-by-side.

Feature-bundle relationship. In v1, this object is populated from fixtures: a session calendar, an event fixture, and
liquidity/volatility regime tags per snapshot. In v1.1, these fields can be populated from real providers.

Placement. v1, in basic form.

Anti-score guarantee. All fields are categorical labels or timestamps. There is no numeric summary, no rank, and no
combinable scalar. A rule in tests/unit/test_hft_adjacent_boundary.py asserts that no numeric summary method is
added to this class.


16.2 ExecutionQualityAdvisory

 # core/payloads.py (addition)
 @dataclass(frozen=True)
 class ExecutionQualityAdvisory:
        snapshot_id: str
        ticker: str
        captured_at: datetime
        level: Literal["GREEN", "YELLOW", "RED"]
        reasons: list[Literal[
             "wide_spread", "thin_depth", "event_window",
             "session_edge", "elevated_vol", "stale_data"
        ]]
        suggested_action: Literal[
             "OK_TO_RESEARCH_ENTRY",
             "DEFER_RESEARCH_ENTRY",
             "INSUFFICIENT_INFO"
        ]
        freshness: FreshnessMeta
        status: Literal["OK", "DEGRADED", "UNAVAILABLE"]


Purpose. Advise on research-entry quality. Does not route orders. Does not execute anything. Suggests “OK” or “defer”
only.

Relationship to ScorePayload . Orthogonal. Never modifies, never modified by scores.

Relationship to feature bundles. Inputs (spread, depth, event window, session phase) live on fixtures in v1. A simple
rules engine in scoring/execution_quality.py maps those inputs to a level and reasons. The engine sits in scoring/ for
code-locality reasons with other rules modules, but it does not write to ScorePayload . A test enforces this.

Placement. v1, fixture-backed simple form.

Anti-score guarantee. The level field is a categorical traffic light, not a 0–100 score. reasons is an enumerated list,
not a combinable weight. suggested_action is a categorical recommendation, not a probability or expected value.


16.3 MicrostructureOverlay

 # core/payloads.py (addition)
 @dataclass(frozen=True)
 class MicrostructureOverlay:
        snapshot_id: str
        ticker: str
        captured_at: datetime
        spread_bps: float | None
        depth_summary: Literal["thin", "normal", "deep"] | None
        imbalance_tag: Literal["bid_heavy", "balanced", "ask_heavy", "undefined"]
        fragility_tag: Literal["calm", "elevated", "fragile"]
        freshness: FreshnessMeta
        status: Literal["OK", "DEGRADED", "UNAVAILABLE"]


Purpose. Richer interpretation of book and liquidity state for v1.1+. Shows what kind of environment the user is reading
the scores against.

Relationship to ScorePayload . Overlay-only. Renders visually below everything else on Opportunity and Live. Cannot
produce a numeric score. Cannot be summed, averaged, or combined with score fields.

Relationship to feature bundles. In v1, this object exists as an interface-compatibility stub that always returns
status=UNAVAILABLE . In v1.1, it is populated from real order-book data if and only if a provider is integrated and tested.

Placement.

   v1: stub only. Object type exists for interface continuity; the UI renders an “overlay unavailable” state for every ticker.

   v1.1: live when real book data is available for a curated subset of tickers.

Anti-score guarantee. spread_bps is a raw measurement, not a score. depth_summary , imbalance_tag , and
fragility_tag are categorical. No combinable scalar exists.


16.4 MicrostructureResearchState
Not a runtime object. A repo governance artifact. Lives as YAML in docs/research/microstructure/state.yaml :


 topics:
    - id: research-001
      title: "Quote imbalance signal exploration"
      status: exploring      # exploring | paused | closed
      artifacts:
        - docs/research/microstructure/imbalance-notes.md
      decision: null         # null | implement_v1_1 | defer_indefinitely | closed_no_implementation
      opened_at: 2026-04-17
      last_reviewed: 2026-04-17


Purpose. Track what is being explored in the Path 4 research lane without any runtime or UI presence. Governance-only.

Relationship to ScorePayload . None.

Relationship to feature bundles. None.

Placement. Research-only. Never compiled into runtime. Never imported by any page or service.

Anti-score guarantee. This is a YAML file. It has no code path to any scoring or rendering layer.


```


---

## § 31

```
31. Schema additions and new helper objects
Nine helper objects. Each is a helper layer object, not a canonical object. Each carries a freshness stamp where applicable
and an explicit status. Each is designed to avoid two failure modes simultaneously: (a) corrupting the deterministic score
core, (b) introducing any pooled-capital primitive.


31.1 BasketDefinition

 # core/payloads.py (addition)
 @dataclass(frozen=True)
 class BasketDefinition:
      basket_id: str                         # stable UUID
      slug: str                              # human-readable, e.g., "semiconductors-core-2026-q2"
      name: str                              # display name
      thesis: str                            # 1-3 sentence basket thesis
      basket_type: Literal[
           "industry_cluster",
           "complementary_sleeve",
           "substitute_compare",
           "tactical_basket",
           "quality_basket",
           "theme_sleeve"
      ]
      owner_user_id: str
      created_at: datetime
      updated_at: datetime
      version: int                           # increments on any constituent/weight change
      status: Literal["draft", "active", "archived"]
      persona_context_id: str | None         # optional persona under which basket was authored
      visibility: Literal["private", "team_share"]        # no public, no external


Purpose. The basket itself. Represents a named grouping of tickers with a thesis.

Relationship to ScorePayload . None directly. A basket is a container. Scoring happens per constituent via the canonical
engine.

Relationship to journal positions. Orthogonal. A journal entry may reference a basket_id for context but is not a basket.

v1 placement. Yes.

Anti-drift guarantee. visibility is strictly private or team_share in v1. No public or external value exists. The
enum is enforced at schema level.


31.2 BasketConstituent

 @dataclass(frozen=True)
 class BasketConstituent:
      basket_id: str
      ticker: str
      role: Literal["core", "complement", "hedge", "substitute", "candidate"]
      target_weight_pct: float                    # 0.0 to 100.0
      min_weight_pct: float                       # lower band
      max_weight_pct: float                       # upper band
      rationale: str                              # why this ticker is in this basket
      added_at: datetime
      added_by_user_id: str

Purpose. A single ticker inside a basket, with its explicit role and target weight.

Relationship to ScorePayload . Each constituent has its own ScorePayload via the canonical engine. BasketConstituent
does not modify it.

v1 placement. Yes.

Anti-drift guarantee. role is categorical, not numeric. Weight bands are declarations of intent, not trading instructions.


31.3 BasketSnapshot

 @dataclass(frozen=True)
 class BasketSnapshot:
      basket_id: str
      basket_version: int
      snapshot_id: str
      captured_at: datetime
      constituent_payloads: dict[str, ScorePayload]           # per-ticker, read-only references
      aggregate_data_confidence_distribution: dict[str, float]             # {"p10", "p50", "p90"}
      aggregate_break_risk_distribution: dict[str, float]                  # same shape
      aggregate_opportunity_distribution: dict[str, float]                 # same shape
      constituent_status_counts: dict[ScoreStatus, int]
      freshness: FreshnessMeta
      status: Literal["OK", "DEGRADED", "UNAVAILABLE"]


Purpose. A point-in-time snapshot of the basket’s state, composed from per-constituent ScorePayloads.

Relationship to ScorePayload . Composes, does not aggregate into scalar. The snapshot exposes distributions
(p10/p50/p90 or quartiles), counts (how many constituents are OK/DEGRADED/UNAVAILABLE), and per-constituent
references. It does not expose a single “basket opportunity score” or “basket break risk score.”

Critical anti-drift rule. No field in this class may be a scalar summary of scores. Adding a field like avg_opportunity or
combined_break_risk is a severe violation. Enforced by tests/unit/test_basket_no_scalar_score.py , which inspects
the class and fails if any numeric field’s name matches forbidden patterns: avg_* , mean_* , combined_* , composite_* ,
overall_* , total_score , rank .

v1 placement. Yes.


31.4 BasketShadowPosition

 @dataclass(frozen=True)
 class BasketShadowPosition:
      shadow_id: str
      follower_user_id: str
      basket_id: str
      basket_version: int                      # pinned to the version the user followed
      shadow_capital_notional: float           # user-chosen notional for their own tracking
      start_date: date
      close_date: date | None
      current_status: Literal["open", "closed"]
      persona_context_id: str | None
      notes: str


Purpose. A single user’s notional commitment to a basket model. Each user’s own bookkeeping.

Relationship to journal positions. Distinct table. Shadow positions are modeled, not real. A shadow position does not
become a journal position unless the user explicitly creates a journal entry from it.

Critical anti-drift rule. shadow_capital_notional is a number the user chose for their own tracking purposes. It does not
represent capital at risk, capital managed, capital committed to anyone else, or capital available for anyone else. It is not
pooled. It is not aggregated across users. There is no table that sums shadow_capital_notional across
follower_user_id values. tests/unit/test_no_pool.py fails CI if such aggregation exists.

v1 placement. Yes.

Naming lock. The field is shadow_capital_notional (not capital , not aum , not investment , not subscription ).


31.5 BasketMemberShadowPosition

  @dataclass(frozen=True)
  class BasketMemberShadowPosition:
      shadow_id: str                         # parent BasketShadowPosition
      basket_id: str
      ticker: str
      shadow_shares_notional: float          # derived, not real shares
      shadow_entry_price: float
      shadow_entry_date: date
      shadow_close_price: float | None
      shadow_close_date: date | None
      shadow_status: Literal["open", "closed"]


Purpose. Per-constituent breakdown of a shadow position.

Derivation rule. shadow_shares_notional = (shadow_capital_notional × target_weight_pct / 100) /
shadow_entry_price . Always derivable from the parent shadow position and the basket version’s constituents. They are
not real shares, never real, and there is no database field that represents real shares as derived from a shadow position.

v1 placement. Yes.

Anti-drift guarantee. No method exists to convert BasketMemberShadowPosition into an actual trade order or broker
payload. No page renders a “submit this shadow as real trades” control. The schema and UI both forbid this transition in
v1.


31.6 BasketReviewMetrics

  @dataclass(frozen=True)
  class BasketReviewMetrics:
      basket_id: str
      basket_version: int
      review_window_start: date
      review_window_end: date
      notional_return_pct: float                      # modeled, from shadow positions
      contribution_by_constituent: dict[str, float]          # per-ticker contribution to notional_return
      drift_vs_target: dict[str, float]               # per-ticker realized weight minus target weight
      concentration_metric: float                     # HHI or similar, computed at basket level
      vs_benchmark_notional: float                    # basket notional return minus benchmark return
      persona_fit: Literal["strong", "adequate", "weak", "mixed"]            # categorical
      sample_size_note: str                           # explicit sample-size caveat
      freshness: FreshnessMeta
      status: Literal["OK", "INSUFFICIENT_SAMPLE", "DEGRADED"]


Purpose. Basket-level analytical output for the Review page.

Critical framing rule. notional_return_pct is modeled from shadow positions over the review window. It represents
what the model would have produced for a user who followed the basket exactly. It does not represent realized investor
returns. UI rendering of this field always carries the caveat “Modeled from shadow positions. Not realized returns.” Copy

lock in copy/locks.py .

v1 placement. Scaffolded in v1 (renders “insufficient sample” until enough basket snapshots exist). Real analysis in v1.1.


31.7 BasketExecutionQualityAdvisory

 @dataclass(frozen=True)
 class BasketExecutionQualityAdvisory:
      basket_id: str
      snapshot_id: str
      captured_at: datetime
      aggregate_level: Literal["GREEN", "YELLOW", "RED"]
      constituent_advisories: dict[str, ExecutionQualityAdvisory]           # per-ticker references
      sequencing_guidance: list[SequencingHint]          # which constituent to research first, with reasons
      aggregate_reasons: list[str]                       # basket-level reasons, e.g., "3 of 5 constituents RED"
      freshness: FreshnessMeta
      status: Literal["OK", "DEGRADED", "UNAVAILABLE"]


 @dataclass(frozen=True)
 class SequencingHint:
      ticker: str
      order_rank: int                       # 1 = research first
      reason: Literal[
           "lowest_spread", "strongest_data_confidence",
           "cleanest_session_window", "highest_opportunity",
           "lowest_break_risk", "mixed"
      ]


Purpose. Basket-level aggregation of Path 2 (Execution Quality Assistant) helper output.

Critical anti-drift rule. aggregate_level is strictly a function of constituent_advisories , not a new computation. The
function is: any RED constituent → aggregate RED; otherwise any YELLOW → aggregate YELLOW; otherwise GREEN. No
weighted averaging. No hidden composite. Enforced in tests/unit/test_basket_advisory_aggregation.py .

Sequencing guidance note. sequencing_guidance suggests an order for research entry, not order placement. No
“place order for ticker X first” semantics. The UI renders this as “If you choose to research-enter the basket constituents,
here is a suggested sequence based on execution conditions.”

v1.1 placement. v1 provides interface stub returning UNAVAILABLE .


31.8 BasketIntradayTacticalContext

 @dataclass(frozen=True)
 class BasketIntradayTacticalContext:
      basket_id: str
      snapshot_id: str
      captured_at: datetime
      market_phase: Literal["pre_market", "open", "mid_day", "close", "post_market"]
      constituent_contexts: dict[str, IntradayTacticalContext]           # per-ticker references
      correlated_event_windows: list[CorrelatedEventWindow]             # overlapping events across constituents
      basket_liquidity_profile: Literal["uniform_normal", "mixed", "thin_heavy", "uniform_thin"]
      basket_volatility_profile: Literal["uniform_normal", "mixed", "elevated_heavy"]
      freshness: FreshnessMeta
      status: Literal["OK", "DEGRADED", "UNAVAILABLE"]


 @dataclass(frozen=True)
 class CorrelatedEventWindow:
      start_date: date
      end_date: date

       affected_constituents: list[str]
       event_descriptions: list[str]      # e.g., ["NVDA earnings 2026-05-22", "AMD earnings 2026-05-23"]


Purpose. Basket-level intraday and event awareness. Surfaces when multiple constituents have overlapping event
windows (earnings clusters) or liquidity asymmetry.

v1.1 placement. v1 stubs UNAVAILABLE . v1.1 populates from per-constituent intraday context.

Anti-drift guarantee. All fields are categorical or structured labels. No scalar summary exists.


31.9 BasketMicrostructureOverlay

 @dataclass(frozen=True)
 class BasketMicrostructureOverlay:
       basket_id: str
       snapshot_id: str
       captured_at: datetime
       correlated_fragility_tag: Literal["calm", "mixed", "elevated_heavy", "fragile_heavy"]
       liquidity_asymmetry_tag: Literal["balanced", "asymmetric", "concentrated_thin"]
       basket_timing_caution: Literal["none", "mild", "material"]
       constituent_overlays: dict[str, MicrostructureOverlay]
       freshness: FreshnessMeta
       status: Literal["OK", "DEGRADED", "UNAVAILABLE"]


Purpose. Basket-level microstructure overlay. v1.1 and only when real order-book data is available for at least a subset of
constituents.

v1.1 placement. v1 stub. v1.1 live only for curated baskets where per-constituent overlays are available.

Anti-drift guarantee. Overlay-only, below all other basket content. No scalar. Cannot modify ScorePayload or any basket-
level analytical output.


```


---

## § 33

```
33. Hard anti-drift rules and naming rules

Forbidden concepts
   Pooled capital across users or across any external parties

   Fund or ETF framing in any internal object, field, UI copy, or file name

   Share issuance, unit issuance, NAV calculation, subscription/redemption

   Shared ownership of a basket (a basket has one owner; followers have independent shadow positions)

   External participant enrollment

   Automated execution of basket rebalancing

   Performance marketing claims about baskets as investment products

   Any UI element that collects money or processes payment for basket access

   Any basket-level signal promoted to a canonical score

   Any attempt to render BasketReviewMetrics.notional_return_pct as realized investor returns


Allowed concepts

   Per-user shadow positions (each user’s own bookkeeping)

   Multi-user independent following of the same basket template (no cross-user aggregation)

   Basket-level distributions (p10/p50/p90 over constituent scores)

   Basket-level categorical states (GREEN/YELLOW/RED, OK/DEGRADED/UNAVAILABLE)

   Basket review metrics computed over shadow positions, labeled as notional

   Basket-level integration with Paths 1–3 overlays (advisory, context, interpretation only)

   Basket versioning (immutable history of constituent changes)

   Basket-level Learn topics


Naming locks (enforced by linter)
Allowed internal names:

    Basket Lab , Model Portfolio , Strategy Sleeve

    BasketDefinition , BasketConstituent , BasketSnapshot

    BasketShadowPosition , BasketMemberShadowPosition

    BasketReviewMetrics

    BasketExecutionQualityAdvisory , BasketIntradayTacticalContext , BasketMicrostructureOverlay

    Self-Directed Follow Mode , follower_user_id , shadow_capital_notional , shadow_shares_notional

Forbidden terms (a CI linter scans the codebase, including comments, docstrings, copy files, and fails the build on any
match):

    ETF , Exchange Traded Fund , fund (as a noun), fund units , mutual fund

    share class , units sold , unit issuance , NAV , net asset value

    pooled investor account , pooled capital , capital pool

    mini fund , internal ETF , unregistered ETF

    subscription , redemption (in the fund sense)

    investor enrollment , invite investors

The linter allows these words in explicitly marked contexts: docs/research/basket_lab_regulated_future/ (Path 34
research lane), the BASKET_LAB_DEFERRED_REGULATED_PRODUCT_PATH.md file itself (which defines the boundary by naming
what is forbidden), and markdown documentation that explicitly uses the terms to call out the boundary. Elsewhere, they
are errors.


Anti-pool rule (structural)
No database table joins shadow positions across users. The schema enforces:

    basket_shadow_position.follower_user_id is scoped per-row.

   No aggregation function exists that sums shadow_capital_notional across follower_user_id values.

   No endpoint returns “total capital following basket X.”

   No UI renders “total followers’ capital” for any basket.

A test tests/unit/test_no_pool.py fails CI if:

   Any SQL query aggregates across follower_user_id .

   Any Python function takes a list of BasketShadowPosition objects from multiple users and returns a scalar.

   Any UI component renders a total that implies pooling.


Score impact rule (extended from score trio lock)
No Basket Lab object writes to ScorePayload fields. Enforced in scoring/no_composite_guard.py extension: the guard
additionally rejects imports of any Basket* class inside the scoring engine module.


Helper aggregation rule
Basket-level advisories ( BasketExecutionQualityAdvisory , BasketIntradayTacticalContext ,
BasketMicrostructureOverlay ) are strictly functions of constituent-level helpers. They never introduce new helper
categories; they aggregate existing ones. The aggregation function is pure and tested. No ML, no learned weights, no
hidden composites.


```


---

## § 4

```
4. Trade review. Table of every closed trade with: ticker, dates, entry scores, position size, realized return, benchmark-
   matched return, rule-compliance flag, override status.

```


---

## § 46

```
46. Validation Layer architecture
The Validation Layer is a strengthening layer, not a product pivot. It does not change the score engine, the route flow, the
qualitative overlay scope, or the HFT-adjacent boundary. It adds four things: a hard application-mode lock, a four-gate
evaluation framework, a validation dashboard as a Review subsection, and a decision-record schema that makes every

tactical decision auditable.


46.1 Why this layer exists
The product’s central question at this stage is not “does this make money?” It is “does this produce disciplined,
benchmark-aware, repeatable decision quality?” The Validation Layer answers that question with structured evidence
instead of anecdotes.

The test population is tiny self-funded accounts — Gavin’s own capital, at sizes where a loss is a research-tuition expense
and a gain is a signal, not a livelihood. The layer’s design assumes:

   Small sample sizes matter. Every metric carries its n=X subscript.

   Discipline is the primary outcome, not return. A losing quarter with perfect process discipline is a better data point
   than a winning quarter with override-heavy chaos.

   Benchmark-awareness is non-negotiable. A return number without its benchmark comparison is vanity.

   Rule-break counts are first-class citizens, not footnotes.


46.2 Mode lock

 # core/engine_mode.py (new)
 class EngineMode(Enum):
      PERSONAL_VALIDATION_ONLY = "personal_validation_only"
      # No other values in v1. Adding a value is a governance change, not a PR.


A single-valued enum in v1. The mode is read at app startup from a locked config file ( config/engine_mode.toml ),
rendered into the research-only banner’s second line (“Mode: Personal Validation Only”), and passed through to every
gate evaluation as an invariant. Changing the value requires:

```


---

## § 49

```
49. Anti-drift rules for proof-of-concept testing

Proof-of-concept testing has specific failure modes distinct from the boundary issues Parts II and III guard against. This
section enumerates them and their controls.


49.1 Vanity metric drift
Risk. Cherry-picking the best-looking metrics (e.g., showing total return without drawdown; showing hit rate without
expectancy).

Control. The Validation Dashboard presents metrics in fixed groupings. Every return metric appears with its drawdown.
Every win rate appears with its expectancy. The Quarter Packet structure is fixed; you cannot generate a packet that omits
a required section. Test: test_quarter_packet_structure.py verifies the packet generator refuses partial output.


49.2 Sample-size-blindness drift
Risk. Reporting metrics over tiny samples without the sample-n, creating false precision.

Control. Every metric on the Dashboard carries its sample-n subscript. The Performance Gate refuses to return PASS
below 30 closed trades. Any metric below its sample-n gate renders “Insufficient sample” instead of a number. Test:
test_review_sample_gates.py verifies this across every metric.


49.3 Post-hoc rule adjustment drift
Risk. Adjusting the tiny-account rules (size caps, drawdown kill switches, invalidation grace period) mid-quarter to avoid a
FAIL signal.

Control. Rules are versioned. A rule change creates a new version. The Quarter Packet reports gate status against the rule
version that was in effect at the start of the quarter, not the end. A rule change mid-quarter is logged and surfaces as a
flag in Panel 2 (Rule Adherence). Test: test_rule_version_pinning.py verifies gate evaluation uses the correct version.


49.4 External capital drift
Risk. Even a single external dollar — a friend’s money, a partner’s money, a joint account — flipping the product out of
personal-validation mode without the mode lock catching it.

Control. The mode lock is structural. EngineMode.PERSONAL_VALIDATION_ONLY is the only valid value in v1. The
Legal/Compliance Gate fails if any other mode value is referenced anywhere in the code. Changing the mode requires:

```


---

## § 5

```
5. Score review. Panel 3 from the Dashboard, exported.

```


---

## § 6

```
6. Process review. Panel 2 from the Dashboard, exported.

```


---

## § 8

```
8. Lessons and adjustments. A structured list: identified issues (engine / operator / regime), proposed adjustments (to
   rules, to size caps, to cadence, to persona weights), and an explicit “no adjustment” option per issue if Gavin wants to
   observe another quarter before acting.

The packet is proof, not marketing. A test validates the packet generator refuses to omit the gate-status section or the
disclaimers. Copy lock on every metric label.




```
