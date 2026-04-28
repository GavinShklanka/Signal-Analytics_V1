### PROMPT SHELL-80-app-shell — app.py entry, navigation, theme

Model:        claude-opus-4-7
Role:         Executor
Depends on:   COMP-40-core-components, STATE-30-session, FOUND-01-engine-mode
Produces:     app.py, .streamlit/config.toml

--- SYSTEM ---
You are implementing the app shell — the entry point, the global chrome, the navigation. Everything users see at the top of every page comes from here. The Streamlit plan §4.1 locks: multipage navigation via `st.navigation`, locked banner injection, persona selector in the sidebar, snapshot selector in dev mode.

Absolute boundaries:

1. **The research-only banner and the compliance banner render on every page.** They are injected by `app.py`, not by each page manually. A page that skips them is broken by definition. The integration test `test_banner_presence.py` verifies this.
2. **The persona selector and snapshot selector live in the sidebar, not the page canvas.** Pages read from `AppSession`, not from page-level selectors.
3. **The engine mode is read and displayed in the compliance banner at startup.** If `CURRENT_ENGINE_MODE != EngineMode.PERSONAL_VALIDATION_ONLY`, the app refuses to start and shows an error page.
4. **Navigation order is locked.** Home, Radar, Opportunity, Allocation, Execute, Live (primary flow) · Portfolio, Review (holdings + proof) · Learn · Basket Lab (parallel). Visually grouped per dashboard preview §2.

--- USER ---
Produce `app.py` and `.streamlit/config.toml`.

### app.py

Entry point. Responsibilities:

1. `st.set_page_config(page_title="Investor Decision Engine", page_icon=None, layout="wide", initial_sidebar_state="expanded")` — no icon, no emoji.
2. Import & run `from scoring.no_composite_guard import run_guard as _run_composite_guard; _run_composite_guard()` at startup — if it raises, show a st.error screen naming the violation and `st.stop()`.
3. Verify engine mode: `from core.engine_mode import CURRENT_ENGINE_MODE, EngineMode; assert CURRENT_ENGINE_MODE == EngineMode.PERSONAL_VALIDATION_ONLY`. If it doesn't, render an error screen and stop.
4. Initialize `AppSession` via `get_session()`.
5. Render sidebar chrome:
   - Wordmark row: `st.sidebar.markdown("**Investor Decision Engine**  \n<span style='font-size:11px;color:#8a8a8a;'>v1.0 — internal</span>", unsafe_allow_html=True)`
   - Persona selector: a `st.sidebar.selectbox("Research persona", options=["gavin", "aidan", "neutral"], ...)` bound to `session.persona_id`. Small caption below: "Adjusts score weights. Does not change raw facts."
   - Snapshot selector (dev mode only — controlled by a boolean env var `IDE_DEV_MODE`): `st.sidebar.selectbox("Snapshot", options=registered_snapshots())`.
6. Render top header via the two-row banner components:
   - Row 1: `render_research_only_banner()` — dark navy background (via custom CSS injected from .streamlit/config.toml + unsafe_allow_html=True here).
   - Row 2: context strip with the four intraday chips (session-phase, event, liquidity, volatility) — market-wide on Home, ticker-specific elsewhere.
7. Construct navigation via `st.navigation` with explicit page ordering:

```python
pages_primary = [
    st.Page("pages/1_Home.py", title="Home", default=True),
    st.Page("pages/2_Radar.py", title="Radar"),
    st.Page("pages/3_Opportunity.py", title="Opportunity"),
    st.Page("pages/4_Allocation.py", title="Allocation"),
    st.Page("pages/5_Execute.py", title="Execute"),
    st.Page("pages/6_Live.py", title="Live"),
]
pages_holdings = [
    st.Page("pages/7_Portfolio.py", title="Portfolio"),
    st.Page("pages/8_Review.py", title="Review"),
]
pages_learn = [st.Page("pages/9_Learn.py", title="Learn")]
pages_basket = [st.Page("pages/10_Basket_Lab.py", title="Basket Lab")]

nav = st.navigation({
    "Primary flow": pages_primary,
    "Holdings & Review": pages_holdings,
    "Learning": pages_learn,
    "Basket workflow": pages_basket,
})
nav.run()
```

8. Footer strip: fixture watermark + build version + "How to read this page →" link. Rendered after `nav.run()` return? In Streamlit multipage with `st.navigation`, `nav.run()` renders the page into the main canvas; footer injection is better handled by each page calling `render_watermark(...)` at the end, so the footer lives per-page but from a shared component. Keep `app.py` focused on navigation + banners; footer in each page.

### Error screen helpers

Define two private functions in `app.py`:

```python
def _render_composite_violation_screen(exc: Exception) -> None:
    st.error("STRUCTURAL BOUNDARY VIOLATED")
    st.markdown(
        "The composite-score guard detected a violation. The app cannot start. "
        "See scoring/no_composite_guard.py for details."
    )
    st.code(str(exc))
    st.stop()


def _render_mode_lock_violation_screen() -> None:
    st.error("ENGINE MODE LOCK VIOLATED")
    st.markdown(
        "This build is locked to EngineMode.PERSONAL_VALIDATION_ONLY. "
        "Changing this requires a canonical update in "
        "docs/canonical/VALIDATION_LAYER_MODE_LOCK.md and legal/compliance review."
    )
    st.stop()
```

### .streamlit/config.toml

```toml
[theme]
base = "light"
primaryColor = "#0d6b66"            # deep teal accent, muted
backgroundColor = "#f7f6f2"         # off-white
secondaryBackgroundColor = "#eeede8"
textColor = "#1a1a1a"
font = "serif"                      # research-tool aesthetic; serif for long-form pages

[server]
enableStaticServing = false
enableXsrfProtection = true
maxUploadSize = 50

[browser]
gatherUsageStats = false

[client]
showErrorDetails = true
toolbarMode = "minimal"             # hide the "Made with Streamlit" flourishes
```

IMPORTANT NOTES:
- Use `st.navigation` API (Streamlit 1.36+). This requires `streamlit >= 1.36`. The requirements.txt (written by the deploy prompt) pins this.
- Banner strings come from `copy.locks` — import and render verbatim.
- No emojis in titles, labels, or captions.
- No custom JS. Any styling is via the config.toml or a small CSS injection block.

Spec references:

#### Streamlit Plan §4.1 — Multipage architecture
{{pdf.streamlit_plan.4.1}}

#### Streamlit Plan §4.6 — Page-to-page navigation
{{pdf.streamlit_plan.4.6}}

#### Dashboard Preview §2 — Dashboard shell and chrome
{{pdf.dashboard_preview.2}}

--- SUCCESS CRITERIA ---
- `streamlit run app.py` launches without error on a fresh checkout.
- Both banners render on every page (the integration test verifies this).
- Composite guard runs at startup and aborts if violated.
- Engine mode is checked.
- Navigation shows four groups in locked order.

--- FAILURE HANDLING ---
- Missing banner injection → remediate.
- Guard bypass → remediate.
- Use of `st.sidebar.page_link` / old multipage approach → migrate to `st.navigation`.
- Emojis in title or labels → remediate.
