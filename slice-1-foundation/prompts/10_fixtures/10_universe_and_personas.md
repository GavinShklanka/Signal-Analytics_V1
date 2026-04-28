### PROMPT FIX-10-universe-personas — Universe, personas, data schemas and loaders

Model:        claude-opus-4-7
Role:         Executor
Depends on:   FOUND-00-payloads
Produces:     fixtures/universe.json, fixtures/personas.json, data/__init__.py, data/schemas.py, data/loaders.py

--- SYSTEM ---
You are producing the fixture starter set and the loading/validation layer. Every fixture is validated with Pydantic at load time — bad fixtures fail loudly.

--- USER ---

### fixtures/universe.json

30-50 tickers spanning at least 5 sectors, biased toward names with rich public disclosure. Each entry: `{ticker, name, sector, sub_industry, exchange}`. Include a mix: mega-cap tech (NVDA, MSFT, GOOGL, AMZN, META, AAPL), industrials (CAT, DE, UNP), financials (JPM, GS, V), healthcare (UNH, JNJ, LLY), consumer (COST, WMT, HD), energy (XOM, CVX), semiconductors (AMD, AVGO, ASML, TSM), plus a small-cap example.

### fixtures/personas.json

Three personas with full weight profiles. Match the `PERSONA_REGISTRY` from `core/personas.py`. Each includes `id`, `display_name`, `description`, `weight_profile`, `cadence_preference`.

### data/schemas.py

Pydantic models for every fixture type (UniverseEntry, PersonaEntry, FeatureBundleEntry, QualitativeSynthesisEntry, ForwardReturnEntry, BenchmarkEntry, IntradayCalendarEntry, EventEntry). Strict validation — unknown fields forbidden, types strict.

### data/loaders.py

Functions:
- `load_universe() -> list[UniverseEntry]`
- `load_persona_registry() -> dict[str, PersonaEntry]`
- `load_feature_bundle(ticker: str, snapshot_id: str) -> FeatureBundle`
- `load_qualitative_synthesis(ticker: str) -> QualitativeSynthesis | None`
- `load_forward_returns(ticker: str) -> list[ForwardReturnEntry]`
- `load_benchmark(series_id: str = "spy") -> list[BenchmarkEntry]`

Each function:
- Decorated with `@functools.lru_cache` (or `@st.cache_data` if Streamlit available).
- Validates via Pydantic at load time.
- Raises a clear `FixtureValidationError` on schema failure naming the offending file and field.

A `FixtureProvider` class implementing `IProvider` wraps these loaders and is the default provider for the engine in v1.

#### Streamlit Plan §5.4, §8 — Fixture strategy
{{pdf.streamlit_plan.5.4}}
{{pdf.streamlit_plan.8}}

--- SUCCESS CRITERIA ---
- Universe has ≥30 tickers spanning ≥5 sectors.
- Pydantic schemas strict.
- Loaders cached and validated.
- `FixtureProvider` satisfies `IProvider` protocol.

--- FAILURE HANDLING ---
- Silent failures on malformed JSON → remediate.
- Missing Pydantic validation → remediate.
