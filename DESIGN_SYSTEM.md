# Signal Analytics — Design System Specification

**Version:** v1.0
**Created:** 2026-04-25
**Status:** Spec-freeze. Governing for all user-facing pages from Prompt 13 onward.
**Authority:** Coach + Gavin, ratified at Slice 1 mid-build (post Prompt 12 seal).
**Override rule:** When a source spec under `slice-1-foundation/prompts/` and this document specify conflicting visual treatment, this document wins. Source specs predate the design-system commitment.

---

## 0. Purpose and scope

This document specifies the visual language, typography, color palette, component patterns, and layout commitments for Signal Analytics' user interface. It is referenced by every page-building prompt (Prompts 13, 14, 15 in Slice 1; subsequent slices' page prompts) and is read before any UI code is written.

It is **distinct from**:

- `README.md` — product identity (what Signal Analytics is)
- `PRODUCT_VISION.md` — seven-layer architecture and user workflows (what it does)
- `MODEL_SPEC.md` — qualitative LLM layer specification
- `SIGNAL_MODEL_SPEC.md` — quantitative signal model (R pipeline, non-governing for current Python code)
- `HANDOFF_2026-04-20.md` — session-handoff and drift discipline
- `BUILD_LEDGER.md` — canonical work-backlog

This document governs how Signal Analytics looks. The other documents govern what it is, what it does, what it produces, and how it is built.

### Aesthetic anchor

**Signal Analytics is a research journal, not a fintech terminal.** Every visual choice in this document serves that anchor. We are not Bloomberg. We are not a trading platform. We are not a consumer fintech app. We are an analyst's structured notebook for self-directed research. Visual choices that read "Wall Street trading floor" or "consumer fintech with neon accents" are wrong by definition.

This anchor produces three derived commitments:

1. **Editorial gravity over technical density.** Headlines have presence. White space is allowed. Numbers are unambiguous but not screaming.
2. **Calm over urgency.** No animation, no flashing, no live tickers in v1. The user reads, thinks, decides — they are not reacting to a feed.
3. **Restraint over polish.** Minimal color palette. No gradients. No glossy treatments. The aesthetic confidence comes from typography and spacing, not from visual effects.

---

## 1. Typography

### 1.1 The three fonts

Signal Analytics uses exactly three fonts. No others appear in any user-facing surface.

| Font | Source | Usage | Weight range |
|---|---|---|---|
| **Instrument Serif** | Google Fonts | Headlines, page titles, section eyebrows, persona-suitability narrative | 400 (regular), 400 italic |
| **IBM Plex Sans** | Google Fonts | Body text, labels, captions, button text, banner copy | 300, 400, 500, 600, 700 |
| **IBM Plex Mono** | Google Fonts | All numeric values, ticker symbols, version strings, code-like UI elements (snapshot IDs, timestamps), table headers in monospaced contexts | 400, 500, 600 |

**Loading.** Fonts are loaded once via Streamlit's CSS injection at app startup. The `@import` statement in the CSS injection includes all three fonts with the weight ranges above.

```css
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@300;400;500;600;700&display=swap');
```

### 1.2 Why these three

**Instrument Serif** for headlines: the modern editorial serif gives presence without being decorative. It signals "this is content worth reading" rather than "this is software." It is the typographic counterweight to the data-density of the rest of the UI.

**IBM Plex Sans** for body: clean, designed for screens, broad weight range, internationally legible. Not a "fintech voice" font (that would be Inter or system-default). Plex Sans is associated with serious technical documentation, which aligns with the research-journal anchor.

**IBM Plex Mono** for numbers and tickers: monospace for any character that the user might compare numerically against another character. Tickers (NVDA vs NVDX), prices ($142.50 vs $14.25), percentages (12.3% vs 1.23%), and timestamps all benefit from fixed-width rendering where the eye can scan columns.

### 1.3 Type scale

| Use | Font | Weight | Size | Line height |
|---|---|---|---|---|
| Page title (h1) | Instrument Serif | 400 | 42px | 1.15 |
| Page title italic verdict | Instrument Serif | 400 italic | 28px | 1.2 |
| Section header (h2) | Instrument Serif | 400 | 22px | 1.25 |
| Sub-section header (h3) | Instrument Serif | 400 italic | 17px | 1.3 |
| Eyebrow label (above headers) | IBM Plex Sans | 500 | 10.5px uppercase, letter-spacing 0.08em | 1.4 |
| Body text | IBM Plex Sans | 400 | 14px | 1.55 |
| Caption / muted note | IBM Plex Sans | 400 | 11.5px | 1.5 |
| Number — large (gauge centers) | IBM Plex Mono | 500 | 36px | 1 |
| Number — medium (card stats) | IBM Plex Mono | 500 | 18px | 1.2 |
| Number — small (table cells) | IBM Plex Mono | 400 | 13px | 1.4 |
| Ticker symbol — header | IBM Plex Mono | 600 | 38px | 1 |
| Ticker symbol — table | IBM Plex Mono | 500 | 14px | 1.3 |
| Button text | IBM Plex Sans | 500 | 14px | 1 |
| Banner text | IBM Plex Sans | 400 | 12.5px | 1.4 |
| Footer | IBM Plex Mono | 400 | 11px | 1.4 |

### 1.4 Italics

Instrument Serif italic is reserved for two specific contexts:

1. **Tactical-environment verdicts** rendered as the second line of the Home page (e.g., "Tactical research-ready.")
2. **Persona-suitability narratives** on the Opportunity page (one or two sentences explaining why the score profile fits the selected persona)

Italics in any other context is wrong. No italicized body text. No italicized chip labels. No italicized button text.

---

## 2. Color palette

### 2.1 The five colors

Signal Analytics uses exactly five named colors plus their derived variants. No other color appears in any user-facing surface.

| Token | Hex | Usage |
|---|---|---|
| `--page-bg` | `#F8F6F2` | Page background. Warm off-white. Never pure `#FFFFFF`. |
| `--ink-primary` | `#1A1F2A` | Primary body text. Headlines. |
| `--ink-secondary` | `#3E4750` | Subtitles, captions, italicized verdicts. |
| `--ink-muted` | `#8A8A8A` | Footers, version strings, "(internal)" markers, deprecated annotations. |
| `--banner-navy` | `#0B1220` | Research-only banner background. Compliance banner background. White text overlaid. |
| `--accent-teal` | `#0F5F56` | Primary accent. Active nav, primary buttons (outlined or filled), teal-bordered containers (sort reminder, validation checklist). |

### 2.2 Semantic colors (derived)

| Token | Hex | Usage |
|---|---|---|
| `--status-positive` | `#3F6B4E` | Score bars in good range. Positive driver badges. Validation check passes. Fresh status. |
| `--status-positive-bg` | `#D4E3DA` | Background tint for positive driver badges. |
| `--status-warning` | `#8B5A1E` | Score bars in middle range. Warning chips. Caution states. Stale status. |
| `--status-warning-bg` | `#EFE0C9` | Background tint for warning chips, execution-quality YELLOW. |
| `--status-negative` | `#7C2D12` | Score bars in bad range. Negative driver badges. Invalidated state. Unavailable status. |
| `--status-negative-bg` | `#E8D0C4` | Background tint for negative driver badges. |
| `--surface-card` | `#FFFFFF` | Card background. The only place pure white is used. |
| `--surface-overlay` | `#EEEAE1` | Qualitative-overlay container background. Slightly warmer than page bg to signal subordinate context. |
| `--border-default` | `#D4D0C8` | Default card border, table border. 1px solid. |
| `--border-dashed` | `#C9C3B8` | Dashed-border treatment for qualitative overlay and parallel-flow elements (Basket Lab card). |
| `--border-emphasis-teal` | `#0F5F56` | 3px left border for sort reminder, validation checklist. |
| `--border-emphasis-amber` | `#8B5A1E` | 3px left border for invalidation strip, execution-quality advisory. |
| `--border-emphasis-positive` | `#3F6B4E` | 3px left border for environment verdict (tactical-research-ready state). |

### 2.3 Color usage rules

1. **Background is `--page-bg`, not white.** Streamlit's default white must be overridden. The off-white reads "paper" and reinforces the research-journal aesthetic.
2. **Banners are navy, never another color.** The two compliance/research-only banners at the top of every page use `--banner-navy` background with white text.
3. **Accent is teal, not blue.** The standard tech-product blue (Bootstrap blue, Streamlit's default `#FF4B4B`) is wrong. Teal `#0F5F56` is the only accent.
4. **Status colors are semantic and direction-aware.** For Opportunity and Data Confidence (higher is better), the mapping is: positive = green, middle = amber, low = red. For Break Risk (higher is worse), the mapping is INVERTED: low value = green, middle = amber, high value = red. This is non-negotiable per `README.md` Boundary 1 — the three scores are independent and do not share a "higher is better" assumption.
5. **No gradient fills anywhere.** Every color is a flat value. Gradients read consumer-fintech.

---

## 3. Component patterns

### 3.1 Banners

Two banners at the top of every page, in this order:

**Research-only banner** (`render_research_only_banner()`, Prompt 11). 100% width, `--banner-navy` background, white text. Left side: text from `text_locks.locks.RESEARCH_ONLY_BANNER`. Right side: green dot (8px circle, `--status-positive`) + "Snapshot 2026-04-15 · Systems OK" in IBM Plex Mono 11.5px.

**Compliance banner** (`render_compliance_banner()`, Prompt 11). 100% width, `--banner-navy` background (slightly darker variant `#1A2332` for visual differentiation from the research banner), white text. Single line: "MODE: PERSONAL VALIDATION ONLY" (IBM Plex Sans 500, uppercase) + "· Research-first internal validation · No broker connection · No external-capital mode · No advisory / PM use" (IBM Plex Sans 400). Right side: "v1.0 — internal" (IBM Plex Mono 400, `--ink-muted`).

### 3.2 Cards

Default card pattern:

```
Background: --surface-card (white)
Border: 1px solid --border-default
Padding: 24px (28px for primary cards on Opportunity page)
Border-radius: 3px
Margin-bottom: 16px between cards
```

**Card variants:**

| Variant | Treatment | Use case |
|---|---|---|
| Default | 1px solid `--border-default` | Most cards |
| Verdict (positive) | 3px left border `--border-emphasis-positive`, 1px other sides `--border-default` | Home page environment verdict when tactical-research-ready |
| Verdict (warning) | 3px left border `--border-emphasis-amber`, 1px other sides | Tactical-degraded state |
| Sort reminder | 3px left border `--border-emphasis-teal`, 1px other sides, slightly warmer bg `#F0EEE9` | Radar sort-reminder strip |
| Invalidation | 3px left border `--border-emphasis-amber`, 1px other sides | Opportunity invalidation strip |
| Validation checklist | 3px left border `--border-emphasis-teal`, 1px other sides | Opportunity validation checklist |
| Qualitative overlay | 1px **dashed** border `--border-dashed`, slightly warmer bg `--surface-overlay` | Opportunity qualitative-overlay container |
| Parallel flow | 1px **dashed** border `--border-dashed`, default bg | Home page Basket Lab card (signals it is parallel to primary flow) |

### 3.3 Score trio

Score trio appears in two render variants per source spec `slice-1-foundation/prompts/40_components/40_core_components.md`:

**`render_compact(payload)`** — used in Radar table rows. Three small horizontal bars side by side. Per bar: 8.5px uppercase label (OPP / BR / DC) + colored fill bar (height 18px, width = score%) + numeric value overlaid in IBM Plex Mono. Color per bar follows direction-aware semantic mapping per §2.3 rule 4.

**`render_full(payload)`** — used on Opportunity page top. Three large semi-circular gauges in three columns. Per gauge:
- SVG semicircle, viewBox `0 0 180 110`, stroke-width 10
- Background arc: `--border-default`
- Foreground arc: semantic color per score and direction
- Center number: IBM Plex Mono 500, 36px, `--ink-primary`
- "/ 100" suffix below center: IBM Plex Mono 400, 13px, `--ink-muted`
- Label below: Instrument Serif 400, 17px, `--ink-primary` ("Opportunity Score" / "Break Risk Score" / "Data Confidence Score")
- Interpretation line: IBM Plex Sans 400, 11.5px, `--ink-secondary` (e.g., "Strong — top bucket for tactical-first")
- For Break Risk only, additional muted line: "lower is safer"

### 3.4 Freshness chips

Per source spec, freshness is rendered as a pill-shaped chip:

```
Padding: 3px 10px
Border-radius: 10px
Font: IBM Plex Sans 500, 11px
```

Three states with semantic backgrounds:

- **Fresh** — `--status-positive-bg` background, `--status-positive` text, label "Fresh · {N}d"
- **Stale** — `--status-warning-bg` background, `--status-warning` text, label "Stale · {N}d"
- **Unavailable** — `--status-negative-bg` background, `--status-negative` text, label "Unavailable"

Every numeric value rendered in the UI carries an adjacent freshness chip. A number without freshness context is not rendered.

### 3.5 Driver badges

Driver attribution renders as inline badges per driver:

```
Display: inline-block
Padding: 2px 8px
Border-radius: 3px
Font: IBM Plex Mono 400, 11.5px
Margin-right: 6px
```

Two states:

- **Positive contribution** — `--status-positive-bg` background, `--status-positive` text, format: "Driver name +N" (e.g., "Revenue growth acceleration +14")
- **Negative contribution** — `--status-negative-bg` background, `--status-negative` text, format: "Driver name -N" (e.g., "Valuation stretched vs sector -8")

### 3.6 Buttons

Three button variants:

| Variant | Background | Border | Text | Use |
|---|---|---|---|---|
| Primary | `--accent-teal` | none | White, IBM Plex Sans 500 14px | Primary action ("Move to Allocation →") |
| Secondary | transparent | 1px solid `--accent-teal` | `--accent-teal`, IBM Plex Sans 500 14px | Secondary action ("Add to journal") |
| Tertiary | transparent | 1px solid `--border-default` | `--ink-secondary`, IBM Plex Sans 500 14px | Tertiary action ("Mark for review") |

Padding: 8px 16px. Border-radius: 3px. No hover animation beyond a subtle background-color shift (≤200ms).

**Action labels are sourced from `text_locks.locks` exclusively.** Do not hardcode strings like "Buy" or "Submit." Per Boundary 1 of `text_locks/forbidden_terms.py`, those strings are forbidden in runtime code.

### 3.7 Sidebar

Sidebar layout (top to bottom):

1. **Wordmark.** "Signal Analytics" in IBM Plex Mono 600 16px. Below: "v1.0 — internal" in IBM Plex Mono 400 11px, `--ink-muted`.
2. **Persona selector.** Streamlit `st.sidebar.selectbox`, label "Research persona", options use `format_func` to display Tactical / Compounder / Neutral while internal IDs remain gavin / aidan / neutral. Help text below: "Adjusts score weights. Does not change raw facts."
3. **Navigation.** Three groups, separated by 12px vertical gaps:
   - Primary flow: Home, Radar, Opportunity, Allocation, Execute, Live
   - Holdings & Review: Portfolio, Review
   - Parallel flow: Basket Lab, Learn
4. **Snapshot selector** (dev mode only, gated on `IDE_DEV_MODE` env var). Streamlit selectbox with snapshot IDs.

Active nav item: `--accent-teal` background tint, `--accent-teal` text. Inactive nav items: `--ink-primary` text, no background.

### 3.8 Tables

Tables use custom HTML rendering via `st.markdown(unsafe_allow_html=True)`, NOT `st.dataframe`. Streamlit's default dataframe rendering is a generic data-grid look that breaks the research-journal aesthetic.

Table structure:

```
Background: --surface-card
Border: 1px solid --border-default
Border-collapse: collapse
Header row: --page-bg background, IBM Plex Sans 500 11px uppercase, letter-spacing 0.05em
Body row: 14px IBM Plex Sans 400 for text cells, 13px IBM Plex Mono 400 for numeric cells
Cell padding: 10px 14px
Row separator: 1px solid --border-default (lighter than table border)
Hover state: --page-bg background tint (subtle)
```

Score trio cells in the Radar table render the `render_compact` component inline.

Gated-out rows (DC < 40 in Radar): rendered at 45% opacity below the main table, with `--page-bg` background instead of `--surface-card`.

### 3.9 Anti-patterns (explicit rejections)

The following appear nowhere in Signal Analytics' UI:

- **Emojis.** No emojis in headers, body text, button labels, status indicators, or anywhere else. Status uses colored chips and dots, not 🟢🟡🔴.
- **Gradient fills.** Every color is flat.
- **Glossy buttons.** No raised, beveled, or shadowed button treatments. Buttons are flat.
- **Neon accents.** No bright pink, neon green, electric blue. Accent palette is defined and locked to `--accent-teal`.
- **Animation.** No transitions longer than 200ms. No fade-ins on page load. No animated counters. No spinner that lasts more than a moment of legitimate computation.
- **Live tickers / blinking values.** Numbers update on snapshot refresh, not in real time. The user reads, thinks, decides — they do not react to a stream.
- **Confetti, success animations, dopamine hits.** This is a research tool. There is no celebration on action.
- **Stock photography or illustrations.** No stock photos. No illustrations. No mascots. The UI is text and data.
- **Tooltips that explain basic concepts.** Tooltips are reserved for terminology disambiguation (e.g., "What is Break Risk?"). They are not used to explain what a button does.
- **Trading-terminal aesthetic.** No black backgrounds. No green-on-black numbers. No red-on-black for negative values. The aesthetic is paper, not screen-trader.
- **Dark mode in v1.** The off-white aesthetic is the v1 commitment. Dark mode is a deferred consideration; if added, it would require its own design-system addendum.

---

## 4. Layout commitments

### 4.1 Page structure (top to bottom)

1. Research-only banner (full width)
2. Compliance banner (full width)
3. Optional context strip (full width, page-specific) — present on Home and Opportunity, absent on Radar
4. Page content — wrapped in standard Streamlit `st.columns` or `st.container` pattern, max-width effectively governed by Streamlit's `layout="wide"` setting
5. Page footer (full width, muted)

### 4.2 Spacing scale

Use these eight values; do not introduce intermediate values:

```
4px   — tight inline spacing (icon to text, badge to badge)
8px   — small gap (within a card section)
12px  — sidebar nav group separator, small vertical gap
16px  — between adjacent cards, between a card and its caption
24px  — within a card (default padding)
28px  — within a primary-emphasis card on Opportunity (score core container)
40px  — between major page sections (e.g., environment verdict and routing-card grid)
60px  — page top/bottom margin, around banners
```

### 4.3 Grid

Two-column or four-column patterns are the norm. Four-column grids use Streamlit's `st.columns(4)`. Two-column grids use `st.columns(2)`. Three-column grids appear only for the score trio render on Opportunity (three gauges, one per score). Five+ column layouts are wrong by default — they read as data-grid, not research-journal.

### 4.4 Page footer

Every page ends with a footer:

```
Background: --surface-card
Border-top: 1px solid --border-default
Padding: 16px 24px
Font: IBM Plex Mono 400, 11px, --ink-muted
```

Left-aligned content: "Reading snapshot {snapshot_id} · Fixture-backed" (until Block 3 lands real data, at which point: "Reading snapshot {snapshot_id} · {provider}-backed").

Right-aligned content: optional contextual link (e.g., "Why three scores stay separate →" on Opportunity).

---

## 5. CSS injection pattern

The design system is delivered to the running app via a single CSS injection at app startup. The CSS file lives at `build/investor_decision_engine/static/design_system.css` and is injected by `app.py` with `st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)`.

The CSS file contains:

1. The `@import` for the three Google Fonts
2. CSS custom properties (variables) for all color tokens defined in §2
3. Streamlit-specific overrides (`.stApp` background, header hiding, etc.)
4. Utility classes for the component patterns in §3 (`.sa-card`, `.sa-card--verdict-positive`, `.sa-chip-fresh`, `.sa-driver-badge--positive`, etc.)

Components in `build/investor_decision_engine/components/` use these utility classes via `st.markdown` with `unsafe_allow_html=True`. A given component's render function is responsible for its own HTML structure; the CSS file provides the visual treatment.

### 5.1 Why CSS injection over Streamlit's theme config

Streamlit's `.streamlit/config.toml` theme system supports primaryColor, backgroundColor, secondaryBackgroundColor, textColor, and font selection. It does NOT support:

- The full type scale described in §1.3
- Multiple fonts (we have three)
- Custom border treatments (3px left borders, dashed borders)
- The detailed component patterns in §3

CSS injection is the only path that delivers the full design system. The `.streamlit/config.toml` theme is set to a minimal baseline (background and primary color), and CSS injection overrides everything else.

---

## 6. Component-level overrides for source-spec ambiguity

Where source specs under `slice-1-foundation/prompts/` describe component appearance, those descriptions are honored unless they conflict with this document. Specific pre-resolutions:

| Source spec says | This document says | Resolution |
|---|---|---|
| "Headlines in larger type" (vague) | Instrument Serif 42px (h1), 22px (h2), 17px (h3) | Use this document's specifics |
| "Numbers in monospace" (vague) | IBM Plex Mono in three sizes per use | Use this document's specifics |
| Individual page specs reference colors as named (e.g., "amber background") | This document's `--status-warning-bg` is `#EFE0C9` | Use this document's hex value |
| Source spec specifies "Investor Decision Engine" branding | Spec freeze rebranded to "Signal Analytics" (per README and BUILD_LEDGER) | Use "Signal Analytics" everywhere |
| Source spec implies default Streamlit aesthetic | This document overrides with full design system | This document wins |
| Source spec specifies a forbidden anti-pattern (e.g., gradient) | Anti-patterns from §3.9 are absolute | This document wins |

When in doubt, this document wins, and the source spec is treated as a behavioral / structural specification rather than a visual one.

---

## 7. Verification checks for design-system compliance

Every page-building prompt (Prompts 13, 14, 15 onward) ends with a verification block that includes design-system compliance checks. These are in addition to the boundary checks (Boundary 1 / 5 / 6 / forbidden integrations) already established in `HANDOFF_2026-04-20.md`.

Design-system verification block:

```powershell
# DS check 1: CSS injection happens at app startup
Select-String -Path "$build\app.py" -Pattern "design_system.css|@import.*Instrument Serif" |
    ForEach-Object { Write-Host "  CSS injection: L$($_.LineNumber)" }

# DS check 2: No hardcoded color values outside the CSS file
$bad_colors = "#FFFFFF|#000000|rgb\(|hsl\(|rgba\(|hsla\("
$matches = Select-String -Path "$build\pages\*.py","$build\components\*.py" -Pattern $bad_colors -ErrorAction SilentlyContinue | Where-Object { $_.Line -notmatch "^\s*#" }
if ($matches) { Write-Host "  FAIL: hardcoded colors in page/component files" } else { Write-Host "  OK: no hardcoded colors" }

# DS check 3: No emoji characters in any user-facing string
$emoji_pattern = "[\u{1F300}-\u{1F9FF}\u{2600}-\u{27BF}]"
$emoji_matches = Select-String -Path "$build\pages\*.py","$build\components\*.py","$build\text_locks\*.py" -Pattern $emoji_pattern -ErrorAction SilentlyContinue
if ($emoji_matches) { Write-Host "  FAIL: emoji characters present" } else { Write-Host "  OK: no emojis" }

# DS check 4: Every numeric render references a freshness context
# (Manual verification — automated check is too fragile to specify in v1)
```

---

## 8. Revision history

**v1.0 (2026-04-25)** — Initial spec. Three fonts (Instrument Serif / IBM Plex Sans / IBM Plex Mono), five-color palette plus semantic derivatives, component patterns honoring source specs and overriding ambiguity, anti-patterns enumerated, layout commitments, CSS-injection delivery pattern, verification block for prompts. Ratified Path 2 (coach-recommended commits, user audit).

---

## 9. Cross-references

- `README.md` §5.2 — persona display labels (Tactical / Compounder / Neutral) implemented via `format_func` per §3.7 sidebar specification
- `README.md` §6 — invariants Boundary 1, Boundary 5, Boundary 6 — preserved by all design system commitments
- `PRODUCT_VISION.md` §2 — primary user workflow, informs the page-structure layout commitments in §4.1
- `text_locks/locks.py` — locked strings for banners, button labels, sort reminders. Design system specifies *how* those strings render; text_locks specifies *what* the strings are
- `slice-1-foundation/prompts/40_components/40_core_components.md` — source spec for the twelve reusable components built in Prompt 11. This document specifies their visual treatment; the source spec specifies their structural contract
- `BUILD_LEDGER.md` §2 Block 1 — Slice 1 closeout, where Prompts 13/14/15 implement the user-facing pages governed by this document
