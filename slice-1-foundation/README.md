# Runtime Slice 1 — Foundation + Scoring + Home/Radar/Opportunity

**Goal:** A runnable Streamlit app with the complete three-score engine, working Home/Radar/Opportunity pages, and placeholder pages for the rest. This is what Aidan sees first when you deploy.

## This slice produces a demo-able app

At the end of this slice, you can run `streamlit run app.py` locally and walk the pages it builds. If this is Slice 4, you can deploy it to Streamlit Community Cloud and share the URL with Aidan.

## Placeholder pages in this slice

Prompt 99 of this slice creates **placeholder pages** for the routes not yet built. Each placeholder renders the research-only banner, the compliance banner, the page title, and a notice explaining it's coming in a later slice. This prevents dead links in the sidebar while you work through the build.

Placeholders created in this slice:
- Allocation
- Execute
- Live
- Portfolio
- Review
- Learn
- Basket Lab

## How to use this package in Claude Dispatch from mobile

1. Upload this entire zip to a fresh Claude Dispatch session.
2. Wait for dispatch to acknowledge it can see the files.
3. Open `EXECUTION_PROMPTS.md` — it has 15 numbered prompts, ready to paste.
4. Paste prompt 1. Wait for dispatch to report completion.
5. Verify the report matches what the prompt asked for.
6. Paste prompt 2. Continue.

**One prompt at a time. Stop condition enforced on every prompt.** Do not paste multiple prompts at once — that's what caused the 3-hour hang in the earlier session.

## What's in this package

```
slice-1-foundation/
├── README.md                    ← you are here
├── ARCHITECTURE_CONTEXT.md      ← the product identity and hard boundaries. Read before starting.
├── BUILD_STATE.md               ← what must exist from prior slices before starting this one
├── EXECUTION_PROMPTS.md         ← 15 numbered dispatch messages, ready to paste
├── MANIFEST_SLICE.yaml          ← this slice's prompts with dependencies
├── prompts/                     ← master prompt bodies (referenced by EXECUTION_PROMPTS.md)
├── spec_context/                ← pre-extracted PDF sections this slice's prompts reference
│   ├── streamlit_plan_sections.md
│   └── dashboard_preview_sections.md
└── source_pdfs/                 ← full PDFs as fallback (optional read)
```

## What gets built in this slice

15 master prompts, generating files under `build/investor_decision_engine/`:

- **FOUND-00-payloads** — writes core/__init__.py, core/payloads.py, core/personas.py...
- **FOUND-01-engine-mode** — writes core/engine_mode.py, config/engine_mode.toml
- **FOUND-02-copy-locks** — writes copy/__init__.py, copy/locks.py, copy/banners.py...
- **FIX-10-universe-personas** — writes fixtures/universe.json, fixtures/personas.json, data/__init__.py...
- **FIX-11-feature-bundles** — writes fixtures/market_snapshots/2026-04-15/feature_bundles/*.json, fixtures/manifest.json
- **SCORE-20-opportunity** — writes scoring/__init__.py, scoring/opportunity.py, scoring/weights.py
- **SCORE-21-break-risk** — writes scoring/break_risk.py
- **SCORE-22-data-confidence** — writes scoring/data_confidence.py
- **SCORE-23-engine-drivers** — writes scoring/engine.py, scoring/drivers.py, scoring/no_composite_guard.py
- **STATE-30-session** — writes state/__init__.py, state/session.py
- **COMP-40-core-components** — writes components/__init__.py, components/score_trio.py, components/freshness_badge.py...
- **SHELL-80-app-shell** — writes app.py, .streamlit/config.toml
- **PAGE-50-home** — writes pages/1_Home.py
- **PAGE-51-radar** — writes pages/2_Radar.py
- **PAGE-52-opportunity** — writes pages/3_Opportunity.py, components/qualitative_panel.py, services/__init__.py...

## After this slice

Slice 2 adds Allocation/Execute/Portfolio/Journal/qualitative-synthesis fixtures.

## If dispatch hangs or drifts

- **Hangs >30 minutes on one prompt** → stop the run, start a fresh dispatch session, re-upload this zip, paste the prompt that was running when it hung. Do not try to resume a hung session.
- **Drift caught in the success report** → reply to dispatch: "The output contains {specific drift}. Regenerate only the affected files. Preserve everything else."
- **Dispatch lost context of prior slices** → paste `BUILD_STATE.md` content into dispatch and ask it to scan `build/investor_decision_engine/` to confirm what exists before continuing.
