# Signal Analytics — Qualitative LLM Layer Specification

**Version:** v1.0-spec-freeze-2026-04-20
**Owner:** Gavin Shklanka
**Reviewers:** MBAN 2026 cohort partner
**Relationship to other spec documents:** Companion to `README.md` and `PRODUCT_VISION.md`. Authoritative specification of Layer 5 (Qualitative LLM Layer) from the seven-layer architecture. Any remaining build prompt or slice spec that contradicts this document is wrong.

---

## 0. Purpose of this document

This is the complete specification of the Qualitative LLM Layer of Signal Analytics. It covers model selection and rationale, deployment topology, RAG architecture, corpus composition and sourcing, structured output schema, citation discipline, failure-closed contract, cost model with budget guardrails, forbidden outputs, evaluation harness, integration surface to the Streamlit runtime, and staged build phases. It is written at a level of specificity sufficient to begin implementation without further product-level decisions.

This document does not cover implementation-level coding details (function signatures, module structure, test file locations). Those belong in a future `llm_layer/` directory's own README once Phase 4.1 begins.

---

## 1. What the Qualitative LLM Layer is

### 1.1 Product purpose

The user has just looked at a ticker's three-score output and maybe run a Monte Carlo on it. They understand the numbers. They do not yet understand the business. Specifically, they want to know:

- What does this company actually do? Not the investor-relations summary — the operational reality.
- What is its competitive moat? What makes revenue sticky or margins defensible?
- What is the supply chain? Who does this company depend on upstream? Who depends on it downstream? Where are the bottlenecks?
- What are the key risks that are not in the numbers? Management risk, regulatory risk, concentration risk, technology disruption risk, customer concentration?
- How does this connect to the ticker's measured scores? Is the business reality consistent with the quantitative signal?

The LLM layer answers these questions. It does so by reading the company's own filings (10-K, 10-Q), the filings of the company's upstream and downstream counterparts, the user's curated research notes in Obsidian, and whatever other corpus content is added over time. It answers only what the sources support, cites every claim, and refuses to speculate when sources are absent.

### 1.2 What it is not

The LLM layer is not an investor-agentic thesis generator. It does not answer questions like:

- "Should I buy AVGO?"
- "What's your target price for NVDA?"
- "Write me a bull thesis for the semiconductor sector."
- "What are your top 10 stock picks for Q2?"
- "Which of these two tickers will outperform?"

These questions are out of scope by architectural design. The reasons: (a) the regulatory posture prohibits personalized advice, (b) the correctness of such outputs is difficult to evaluate, (c) confidently wrong outputs from a financial-reasoning LLM cause measurable harm, and (d) the value of the LLM layer is precisely in the structured-sourcing discipline that agentic thesis generation would break.

The LLM layer is a structured-summarization tool with strict grounding requirements. It is not a conversation partner, not an advisor, not a reasoner about the user's portfolio or goals.

---

## 2. Model selection

### 2.1 Requirements

The model must:
- Be available as open weights (Apache 2.0, MIT, or Llama Community License acceptable) so we retain the option of self-hosting.
- Fit in 4-bit quantized form on a mid-range consumer GPU (24 GB VRAM) or an M-series Mac with 32+ GB unified memory.
- Support at least 8K token context window, ideally 32K+, for retrieval-augmented prompts that include multiple document chunks.
- Produce coherent structured output in instruction-following mode (i.e., the instruct-tuned variant).
- Have strong performance on reading-comprehension and summarization benchmarks; financial-specific performance is not required because we will ground every output in retrieved sources.
- Be actively maintained (release within the last 12 months).

### 2.2 Candidates evaluated

**Llama 3.1 8B Instruct (Meta).** Strengths: widely deployed, strong instruction-following, 128K native context, proven RAG performance, broad ecosystem tooling. License: Llama Community License (permits our use case). Weaknesses: safety tuning sometimes refuses financial-adjacent questions inappropriately; prompt engineering required to work around this.

**Qwen 2.5 7B Instruct (Alibaba).** Strengths: comparable or better reasoning performance on English benchmarks than Llama 3.1 8B, strong at structured-output generation, Apache 2.0 license. Weaknesses: smaller deployment ecosystem than Llama, less extensively tested in production RAG pipelines.

**Mistral 7B Instruct v0.3 (Mistral AI).** Strengths: Apache 2.0, well-understood. Weaknesses: being surpassed by newer 7–8B models on most benchmarks as of 2026; lower investment in continued updates.

**Phi-3 Medium 14B (Microsoft).** Strengths: strong reasoning performance for its size. Weaknesses: 14B is larger than needed for this use case and would complicate Mac Mini self-hosting; MIT license fine.

### 2.3 Selection

**Primary choice: Llama 3.1 8B Instruct.**

Rationale: largest deployment ecosystem, best documented RAG performance, best tooling for hosted inference (Together AI, Fireworks, Groq, Anyscale all serve it). The Community License permits Signal Analytics' personal-research use case. The 128K context window leaves ample headroom for multi-document retrieval prompts.

**Fallback / experimentation target: Qwen 2.5 7B Instruct.** Held as an A/B comparison target. If Llama 3.1 8B exhibits systematic refusal or quality issues on financial queries, we switch. The RAG architecture is model-agnostic; swapping is a configuration change, not a rewrite.

### 2.4 Quantization

**AWQ 4-bit quantization** for all deployments. AWQ (Activation-aware Weight Quantization) produces better quality than GPTQ at the same bitwidth on recent benchmarks, and most serving infrastructure (vLLM, TensorRT-LLM, Ollama) supports AWQ out of the box.

Memory footprint at 4-bit AWQ for Llama 3.1 8B: approximately 6 GB model weights plus 2–4 GB activation overhead depending on batch size and context length. Fits comfortably on M-series Mac with 16 GB+ unified memory for inference; recommended 32 GB+ for headroom.

---

## 3. Deployment topology

### 3.1 Phased approach

**Phase 1 (v1.5 commitment): hosted inference.** Provider: Together AI (primary) or Fireworks (fallback). Llama 3.1 8B Instruct Turbo endpoint. Cost: approximately $0.18 per million input tokens, $0.18 per million output tokens at Together AI's current rates. Expected monthly usage at personal-scale (1–2 user sessions per day, ~20 LLM queries per session, ~5K tokens per query): ~$10–30/month.

**Phase 2 (planned, not committed): self-hosted on Mac Mini.** Hardware target: Mac Mini M4 Pro with 48 GB unified memory (approximately $2500 CAD). Serving stack: Ollama as the runtime, LiteLLM as the compatibility shim so the Streamlit app's LLM-calling code does not change when we migrate. Expected latency: 40–80 tokens/second on M4 Pro, adequate for interactive Streamlit use. Electricity cost negligible.

Migration trigger: either (a) hosted inference costs exceed $50/month consistently, or (b) privacy concerns around sending SEC-filing-derived queries to hosted providers become material, or (c) the Mac Mini is purchased for other reasons and adding LLM serving is marginal.

**Phase 3 (optional): self-hosted with speculative decoding and batching.** Only if Phase 2 latency is insufficient. Techniques include speculative decoding with a draft model (TinyLlama 1.1B as draft for Llama 3.1 8B as target) and continuous batching via vLLM on a rented GPU. Out of scope for v1.5.

### 3.2 Client code

Signal Analytics calls the LLM layer via an abstraction:

```
LLMClient.query(prompt: StructuredPrompt) -> LLMResponse
```

The client implementation is pluggable. Phase 1 implementation routes to Together AI via `openai`-compatible SDK (Together AI supports OpenAI API format). Phase 2 swaps to a local endpoint (Ollama defaults to port 11434 with OpenAI-compatible routes). LiteLLM mediates either way.

Environment variable `SIGNAL_ANALYTICS_LLM_ENDPOINT` selects the provider. Environment variable `SIGNAL_ANALYTICS_LLM_API_KEY` provides credentials (unused for local Ollama). Defaults make Streamlit startup fail clearly if the environment is not configured — no silent fallback to OpenAI or Anthropic APIs, which would incur unexpected cost and send queries to an unintended provider.

---

## 4. Retrieval-augmented generation (RAG) architecture

### 4.1 Corpus composition

The corpus consists of two sources with explicit provenance tags:

**Source A — SEC EDGAR 10-K and 10-Q filings (primary).**

For each ticker in the universe, we ingest the most recent 10-K and the trailing 8 quarters of 10-Qs. Filings come from SEC EDGAR's public full-text search endpoint. We ingest the raw HTML, strip boilerplate, segment by standard SEC section headers (Item 1 Business, Item 1A Risk Factors, Item 7 MD&A, Item 8 Financial Statements, etc.), chunk each section into ~500-token windows with 100-token overlap, and embed each chunk.

Storage: chunks are stored in a Qdrant vector database (local instance in v1.5, upgradeable to Qdrant Cloud if scaled). Each chunk carries metadata: `ticker`, `filing_type`, `filing_date`, `section_header`, `chunk_index`, `source_url`. Every LLM citation returns `source_url` so the user can click through to the original SEC filing.

**Source B — Curated Obsidian vault (secondary, weighted higher).**

The user's Obsidian vault serves as a "second brain" holding:
- User-written research notes on specific tickers ("NVDA supply chain analysis 2026-03-15")
- Clipped article excerpts with provenance (earnings-call quotes, news articles, analyst notes) — user must attribute and date each clip
- Structured annotations ("Moat: #switching-costs #scale #brand", "Risk: #customer-concentration")
- Cross-ticker essays ("Semiconductor-equipment thesis — 2026-Q1")

The vault is the user's working research surface. Notes are written in Markdown with YAML frontmatter containing `tickers`, `tags`, `date_created`, `source_urls` (when clipped from external content). Frontmatter is parsed on ingestion.

Obsidian content is weighted higher in retrieval than SEC filings because it represents the user's curated judgment. Weighting is implemented as a similarity-score multiplier (Obsidian chunks get their cosine similarity multiplied by 1.5 before ranking), with a hard cap of 2 Obsidian chunks per retrieval call to prevent dominance on short queries.

**Source C (deferred to Phase 4.2+): earnings call transcripts, analyst reports.**

Out of scope for v1.5 due to licensing complexity. Seeking Alpha transcripts are ToS-restricted; Motley Fool publishes some freely; paid feeds (FactSet, Bloomberg) are expensive. The ingestion architecture accommodates adding this source without rework — it's a new corpus tag. Adding the content is a separate decision.

### 4.2 Chunking and embedding

- **Chunk size:** approximately 500 tokens, with 100-token overlap between adjacent chunks. Chunk boundaries respect sentence breaks where possible.
- **Embedding model:** `BAAI/bge-small-en-v1.5` as the primary. Runs locally (CPU is adequate), 384-dimension vectors, proven retrieval performance on financial documents. Alternative if quality is insufficient: `OpenAI text-embedding-3-small` at $0.02 per million tokens (one-time cost of ~$20 to embed the full 31-ticker corpus).
- **Vector store:** Qdrant running in Docker locally for v1.5. Collection per corpus type (`sec_filings`, `obsidian_notes`). Metadata filters on `ticker`, `filing_type`, `filing_date` so queries can scope tightly.

### 4.3 Retrieval pipeline

For a query like "Tell me about AVGO's moat":

1. Embed the query using the same model used for corpus embedding.
2. Retrieve top 10 chunks from `sec_filings` collection filtered to `ticker = AVGO`, top 5 chunks from `obsidian_notes` filtered to `tickers contains AVGO`.
3. Apply the Obsidian weight multiplier (×1.5 on cosine similarity) and re-rank the 15 chunks together.
4. Truncate to top 8 chunks (configurable).
5. Apply a minimum similarity threshold (0.65 cosine after weighting). If fewer than 3 chunks pass the threshold, the retrieval pipeline returns `RetrievalInsufficient`, and the LLM layer returns `"Insufficient sources for AVGO on topic 'moat'"` without calling the model.
6. Pass the surviving chunks, plus the structured prompt, to the LLM.

Retrieval-only cost: bounded and local. No per-query API cost for retrieval (embeddings compute locally, Qdrant queries local).

### 4.4 Indexing pipeline

Two components:

**SEC filings ingestion.** Runs offline, on-demand or scheduled. For each ticker:
1. Query SEC EDGAR's search API for latest 10-K and 8 trailing 10-Qs.
2. Download filings as HTML.
3. Parse HTML, strip boilerplate, segment by standard item headers.
4. Chunk each section.
5. Embed each chunk.
6. Upsert to Qdrant with metadata.

Expected corpus size for 31 tickers × (1 × 10-K + 8 × 10-Q) = 279 filings, average ~100 chunks per filing, ~28,000 total chunks. Initial embedding pass: ~30 minutes on local CPU with `bge-small-en-v1.5`, or ~5 minutes at $6 via OpenAI API.

Refresh cadence: quarterly (when new 10-Qs and annual 10-Ks are filed). Manual trigger, not automated.

**Obsidian vault indexing.** Runs continuously or on-demand. Uses the existing `Khoj` (open-source) or `Smart Connections` (Obsidian plugin) for the file-watcher and embedding pipeline, rather than building from scratch. Integration: Khoj exposes an HTTP API that Signal Analytics' retrieval pipeline queries alongside Qdrant. If Khoj doesn't fit the integration, custom implementation is 1–2 days of work.

### 4.5 Prompt construction

The LLM is called with a structured prompt:

```
[SYSTEM]
You are a financial research assistant for Signal Analytics, a personal research tool. 
You produce structured summaries of publicly-traded companies based strictly on the 
retrieved source documents provided. Every factual claim must cite a specific source 
document by its source_url. Do not speculate beyond the sources. If sources do not 
support a claim, say so explicitly. Do not produce investment recommendations, price 
targets, or buy/sell/hold labels.

[RETRIEVED SOURCES]
[Source 1: 10-K for AVGO, filed 2025-12-15, Item 1 Business]
{chunk content}
[Source URL: https://www.sec.gov/...]

[Source 2: Obsidian note "AVGO moat analysis", created 2026-03-10]
{chunk content}
[Source URL: obsidian://vault/signal-analytics/notes/AVGO-moat.md]

...

[QUERY]
Produce a Moat Analysis section for AVGO. Ground every claim in the retrieved sources.
Format: structured JSON matching the MoatAnalysis schema.
```

Output is structured JSON conforming to the schema in §5.

---

## 5. Output schema and rendering

### 5.1 Structured output schema

Every LLM call returns a `TickerBrief` object:

```
TickerBrief:
  ticker: str
  generated_at: datetime (UTC)
  sections:
    - BusinessSummary
    - MoatAnalysis
    - SupplyChainNotes
    - KeyRisks
    - RelevantMetrics
  retrieval_stats:
    chunks_retrieved: int
    chunks_above_threshold: int
    obsidian_chunks_used: int
    sec_filing_chunks_used: int
  model_info:
    model_name: str
    model_version: str
    prompt_tokens: int
    completion_tokens: int
```

Each section has its own sub-schema:

```
BusinessSummary:
  summary_text: str  (2-4 paragraphs, each claim cited inline)
  citations: list[Citation]
  confidence_tier: "High" | "Medium" | "Low"

MoatAnalysis:
  moat_factors: list[MoatFactor]  (each factor has name, description, evidence, citations)
  moat_durability_notes: str  (no numeric score)
  citations: list[Citation]
  confidence_tier: "High" | "Medium" | "Low"

SupplyChainNotes:
  upstream_dependencies: list[SupplyChainRelation]
  downstream_customers: list[SupplyChainRelation]
  bottleneck_notes: str
  citations: list[Citation]
  confidence_tier: "High" | "Medium" | "Low"

KeyRisks:
  risks: list[RiskItem]  (each has name, description, severity_notes (no score), citations)
  citations: list[Citation]
  confidence_tier: "High" | "Medium" | "Low"

RelevantMetrics:
  cross_references: list[MetricCrossReference]  (references to scoring layer and toolkit outputs)
  narrative: str  (describes how business reality connects to quantitative signal)
  citations: list[Citation]
  confidence_tier: "High" | "Medium" | "Low"

Citation:
  source_id: str  (unique chunk ID)
  source_url: str
  source_type: "sec_filing" | "obsidian_note" | ...
  excerpt: str  (the specific sentence or passage cited, <= 30 words per copyright discipline)
  relevance_score: float

MoatFactor:
  factor_name: str  (e.g., "switching costs", "scale economies", "network effects", "brand", "regulatory moat")
  description: str
  evidence: str  (what specifically in the sources demonstrates this factor)
  citations: list[Citation]

SupplyChainRelation:
  counterparty: str
  relationship_type: "supplier" | "customer" | "partner" | "competitor"
  materiality_notes: str  (qualitative, no score)
  citations: list[Citation]

RiskItem:
  risk_name: str
  description: str
  severity_notes: str  (qualitative only — "material", "notable", "disclosed but not quantified", etc.)
  citations: list[Citation]

MetricCrossReference:
  metric_name: str  (e.g., "opportunity_score", "data_confidence", "dupont_roe_decomposition")
  metric_source: str  (which Signal Analytics layer produced it)
  interpretation: str  (how business reality connects to this metric)
```

### 5.2 Confidence tiers

Each section has a confidence tier assigned by the model based on source coverage:

- **High:** three or more distinct sources support the section's claims, ideally including at least one 10-K and one other source. No speculation.
- **Medium:** one or two sources support the claims. Or, claims rely on a single 10-K section without corroboration.
- **Low:** model inference with partial source backing. Individual claims may lack citations. Rendered with a visible "Low confidence" badge.

Confidence tier determination is a prompt instruction to the model, audited against retrieval stats at rendering time. If the model says "High" but retrieval_stats show only 1 chunk_above_threshold, the rendering layer downgrades the badge to "Medium" or "Low" and logs the discrepancy for evaluation review.

### 5.3 Rendering

In Streamlit, the TickerBrief renders as:

- A top banner: `Qualitative Brief for AVGO · Generated 2026-04-20 14:22 UTC · Llama 3.1 8B · 8 sources · Research-only` (the research-only banner persists on every LLM-layer page per architectural boundary 5).
- Confidence legend visible at top.
- Each section as a collapsible expander. Section title includes confidence badge.
- Inline citations rendered as clickable numbered footnotes `[1]`, `[2]` linking to the source_url.
- Citations appendix at section bottom with full citation metadata.
- Relevant Metrics section shows live values from scoring and toolkit layers with click-through to those pages.

---

## 6. Failure-closed contract

The LLM layer fails closed. Failure modes and responses:

1. **Retrieval returns zero chunks above threshold.** Return `TickerBrief` with all sections populated as `"Insufficient sources for [ticker] on topic '[section_name]'"`. Do not call the LLM.
2. **Retrieval returns fewer than 3 chunks per section on average.** Call the LLM, but mark all confidence tiers as "Low" regardless of what the model claims.
3. **LLM returns malformed JSON.** Retry once with a reinforcing prompt ("Return JSON matching the TickerBrief schema exactly."). If second attempt fails, render `"Model output parse failure — please retry in a few seconds."` and log the raw output for debug.
4. **LLM output contains a forbidden term.** Pre-render linter rejects output. See §7 for the forbidden-term list and linter behavior.
5. **LLM output contains an uncited factual claim.** Post-processing strips the uncited claim and logs it. If stripping removes more than 25% of a section's content, the section renders as "Insufficient cited content for [section_name]."
6. **Retrieval or LLM call exceeds 30-second wall-clock timeout.** Render `"LLM layer timeout. Try again or check provider status."` — do not block the rest of the app.
7. **Rate limit or quota error from provider.** Render provider-specific message with guidance ("Hosted inference rate limit reached. Try again in 60 seconds."). Do not silently retry, do not fall back to another model provider.

Every failure mode renders a visible message the user understands. The app does not silently produce a partial brief.

---

## 7. Forbidden outputs and pre-render linter

### 7.1 Forbidden output registry

The LLM's output is run through a linter before rendering. The linter rejects outputs containing any of:

**Recommendation language:**
- "buy", "sell", "hold", "overweight", "underweight" (as verb or noun)
- "recommend", "recommendation", "we recommend", "you should"
- "rating: buy/sell/hold"

**Prediction language:**
- "price target", "target price", "fair value of $X"
- "will outperform", "will underperform", "will beat", "is undervalued by X%", "is overvalued by X%"
- "expected return of X%", "projected to return X%"

**Advisory language:**
- "suitable for your portfolio", "appropriate allocation", "consider adding to your position"

**Composite language (inherited from Boundary 1):**
- "composite score", "overall rating", "combined signal", "conviction score"

**Fund-family language (inherited from Boundary 2):**
- "ETF", "fund", "pooled", "subscription", "redemption", "NAV"

**HFT-adjacent language (inherited from Boundary 3):**
- "order routing", "execution", "fill", "market making"

The list is loaded from `text_locks/forbidden_terms.py` plus an LLM-layer-specific extension in `llm_layer/forbidden_llm_outputs.py`.

### 7.2 Linter behavior

For each section in the LLM output:
1. Tokenize the text.
2. Check for any forbidden term (case-insensitive, word-boundary match).
3. If a match is found:
   - If the match is inside a citation excerpt (i.e., the source text itself uses the word), flag the citation for manual review but do not reject the output. Source text is allowed to contain these words; the model's own generated text is not.
   - If the match is in the model's generated text, reject the output. Render the section as `"LLM output contained forbidden language and was rejected. Please retry or contact the developer."` Log the full offending output for review.

### 7.3 Positive-pattern enforcement

Beyond rejection, the linter also verifies:
- Every factual claim has an inline citation marker.
- No section exceeds 500 words (prevents model runaway).
- JSON structure matches TickerBrief schema exactly.

---

## 8. Evaluation harness

### 8.1 Why evaluation matters here more than most

A financial-domain LLM that hallucinates a 10-K section the user then acts on is a real harm. The linter and failure-closed contract catch the obvious failures; the evaluation harness catches the subtle ones. Evaluation is not optional for this layer.

### 8.2 Evaluation protocol

**Phase 4.2 red-team evaluation:**

1. **Held-out ticker set.** Select 30 tickers for evaluation (20 from the universe, 10 out-of-universe). For each, the user (serving as evaluator) writes a ground-truth brief from their own research: moat factors they know, supply chain they understand, risks they've identified. Time-boxed: ~15 minutes per ticker.
2. **LLM generates briefs for the same 30 tickers** with the production RAG pipeline.
3. **Per-ticker comparison.** For each TickerBrief section, the evaluator marks each LLM-produced claim as one of:
   - **Correct and cited** (claim accurate, source supports it)
   - **Correct but uncited** (claim accurate, no source provided — red-team this as a citation-quality failure)
   - **Plausible but unsupported** (claim plausible-sounding, retrieved sources don't actually support it — hallucination)
   - **Wrong** (claim contradicted by retrieved sources or external knowledge)
   - **Missing** (something the evaluator expected the LLM to say that it didn't)
4. **Metrics computed:**
   - Citation accuracy rate (Correct-and-cited / (Correct-and-cited + Correct-but-uncited))
   - Hallucination rate (Plausible-but-unsupported / Total claims)
   - Error rate (Wrong / Total claims)
   - Coverage (Total claims / Evaluator's ground-truth claim count)

**Acceptance thresholds for Phase 4.2 production quality:**
- Citation accuracy rate ≥ 95%
- Hallucination rate ≤ 5%
- Error rate ≤ 2%
- Coverage ≥ 60% (the model shouldn't say more than the evaluator; 60% overlap with ground truth is sufficient)

Failing any threshold triggers remediation: prompt engineering, corpus expansion, retrieval tuning, or (last resort) fine-tuning.

### 8.3 Ongoing evaluation

After Phase 4.2 passes, rotate 5 tickers per quarter through the evaluation protocol. This keeps drift detection active as the corpus grows and as models are swapped.

---

## 9. Phasing and timeline

### 9.1 Phase 4.1 — RAG prototype (v1.5 commitment)

Scope: minimum viable working system. Deliverables:
- Obsidian vault structure defined with frontmatter schema
- ~5 curated notes manually written to seed the corpus
- SEC EDGAR ingestion for 5 tickers (NVDA, AAPL, AVGO, JPM, XOM — diverse sectors)
- Qdrant running locally with the 5-ticker SEC corpus + 5 Obsidian notes
- `bge-small-en-v1.5` embeddings computed and stored
- Together AI endpoint configured, `openai` SDK wrapper in place
- Streamlit page renders TickerBrief for a user-selected ticker from the 5
- Structured output schema enforced
- Pre-render linter active
- Failure-closed contract honored

Effort: 20–40 focused engineering hours. Achievable in 2–3 weekends.
Runtime cost: ~$0 for embeddings (local), $5–10 for initial prototype LLM usage.

### 9.2 Phase 4.2 — Production-quality RAG

Scope: scale and harden Phase 4.1. Deliverables:
- SEC EDGAR ingestion for full 31-ticker universe
- Obsidian vault organized with 30+ curated notes across the universe
- Khoj or equivalent watching the vault for updates
- Evaluation harness as specified in §8, run against held-out ticker set
- Citation accuracy, hallucination rate, error rate all within thresholds
- Integration with Signal Analytics Streamlit app on multiple pages (Opportunity, Basket Lab detail)
- Cost monitoring dashboard showing monthly LLM spend

Effort: 40–80 engineering hours plus 20–40 hours of corpus curation.
Runtime cost: ~$15–50/month depending on usage.

### 9.3 Phase 4.3 — Self-host migration

Triggered by Mac Mini purchase or cost escalation. Deliverables:
- Ollama installed on target hardware
- Llama 3.1 8B AWQ-4bit model loaded
- LiteLLM shim routes Signal Analytics queries to Ollama endpoint
- Latency benchmark confirms ≥20 tokens/second sustained throughput
- Hosted provider kept as fallback via environment variable switch

Effort: 5–10 hours assuming Mac Mini is acquired for other reasons.

### 9.4 Phase 4.4 — Fine-tuning (optional, deferred)

Triggered only by evidence from Phase 4.2 that specific failure modes cannot be addressed by better prompting or retrieval. If triggered:
- Identify the specific failure mode (e.g., "model consistently misses supply-chain-concentration risk even when sources are present")
- Assemble a training corpus of 200–500 examples demonstrating correct behavior on that failure mode
- Use QLoRA or full fine-tuning on a rented GPU (Runpod, Lambda Labs) — approximately $100–500 compute cost
- Re-evaluate against the Phase 4.2 harness
- Deploy updated weights only if metrics improve and no new failure modes emerge

Explicit decision: Phase 4.4 is not planned. It is an option reserved for evidence-driven activation.

---

## 10. Budget and cost guardrails

### 10.1 Phase 4.1 budget

- Embedding: $0 (local) or $20 one-time (OpenAI)
- LLM inference during development: ~$10–20
- Qdrant: $0 (local Docker)
- Total Phase 4.1: under $50 one-time plus developer time.

### 10.2 Phase 4.2 steady-state monthly budget

- LLM inference at 1–2 sessions/day with ~20 queries per session: $15–30/month
- Qdrant: $0 (local) or ~$25/month (Qdrant Cloud if scaled)
- Obsidian: $0 (free for personal use; Sync subscription ~$5/month if cross-device needed)
- Total Phase 4.2 monthly: $15–60 depending on usage and Qdrant Cloud decision.

### 10.3 Cost alerts

Signal Analytics records per-query cost estimates (prompt_tokens × input_price + completion_tokens × output_price). Monthly cumulative cost displayed on a settings page. If monthly cumulative cost exceeds $75, the LLM layer automatically disables with a message: "Monthly LLM budget exceeded. Re-enable from Settings after reviewing usage." No silent cost overruns.

---

## 11. Integration with Signal Analytics runtime

### 11.1 Module location

The LLM layer lives under `llm_layer/` at the build root:

- `llm_layer/__init__.py`
- `llm_layer/client.py` — LLMClient abstraction, provider routing
- `llm_layer/retrieval.py` — Qdrant query, Obsidian query via Khoj, hybrid ranking
- `llm_layer/prompts.py` — prompt templates per section
- `llm_layer/linter.py` — pre-render forbidden-output check
- `llm_layer/schemas.py` — TickerBrief and sub-section Pydantic schemas
- `llm_layer/budget.py` — cost tracking and monthly cap
- `llm_layer/forbidden_llm_outputs.py` — LLM-layer-specific forbidden term extension

### 11.2 Page-level usage

The Streamlit pages that call the LLM layer:

- `pages/N_Ticker_Brief.py` — primary entry point; user selects a ticker, LLM layer generates brief, renders per §5.3.
- Opportunity page (Slice 1 Prompt 15) — integrated call-out: "View Qualitative Brief" button that navigates to Ticker Brief page with the ticker preselected.
- Basket Lab detail page (Slice 3) — for each basket constituent, a compact Qualitative Brief panel showing top 2 moat factors and top 1 risk per constituent.

### 11.3 Caching

LLM calls are expensive. Caching policy:
- TickerBrief outputs cached per (ticker, snapshot_id, model_name) tuple.
- Cache TTL: unbounded within a snapshot_id. Briefs are reused across user sessions as long as the snapshot hasn't changed.
- Cache invalidation: automatic on snapshot refresh, manual via "Regenerate Brief" button.
- Cache location: SQLite under `state/llm_cache.db`.

---

## 12. Regulatory posture (specific to LLM layer)

The LLM layer is a structured-summarization tool. It reads publicly-available documents (SEC filings, user's own notes) and produces structured summaries with citations. It does not:

- Produce personalized recommendations for consideration
- Generate price targets or return forecasts
- Label any ticker as buy/sell/hold
- Suggest portfolio actions
- Infer thesis narratives beyond what the sources support

These limits are enforced by the forbidden-output linter at the output boundary and by prompt instructions at the input boundary. A violation of either by the model is a bug, not a feature; the linter rejects and the output is not rendered.

Signal Analytics, including its LLM layer, is not registered as an investment advisor, portfolio manager, exempt market dealer, or investment fund manager under any Canadian provincial securities legislation or any National Instrument. The LLM layer is a personal research tool, used by its developer for their own registered retirement accounts at a scale below any threshold triggering registration requirements. It is not a product, not a service offered to any person, and not a substitute for advice from a registered advisor.
