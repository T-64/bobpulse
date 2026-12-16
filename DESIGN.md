# BobPulse — Front-end design (DESIGN.md)

> Decided 2026-12-10. Whoever writes `web/` (IBM Bob or a teammate) follows this file.
> Field meanings come from `docs/DATA_CONTRACT.md` (v2, algo 0.3). This file only decides **how things are shown**: if the two disagree, this file wins on display, the contract wins on meaning.
> Reference build (desktop demo): https://claude.ai/artifact/XRkkNhibkReyRzYDVqc6A1

## 0. What the page answers
**Today, in my field, what is heating up, and what is the evidence.** Every number is compared with the entity's own recent past. The page never compares size between entities.

## 1. Principles
1. **Theme: market board.** A quiet ticker screen: hairline rules, tabular numbers, one accent colour. The accent (IBM blue) means "rising" and nothing else.
2. **Zero computation in the browser.** Scores, changes, low-sample flags, states and order all come from `derived`. The front end only formats (abbreviate, add %, round).
3. **Plain language first.** The main figure is "+52% vs usual" (`derived.change`). σ only appears in tooltips.
4. **Missing means "—".** Any null renders as "—", never as 0 or ±0σ. When `brief` or `insight` is null, its block is not rendered at all.
5. **Fewer words.** Buttons name the action; nothing explains what is already obvious. Every UI string lives in `web/copy.js`. All UI text is English.
6. **Motion only follows the user.** The evidence panel slides in. Nothing auto-scrolls, auto-plays or animates on load.
7. **Desktop first.** The demo runs at 1440 px wide. Narrow screens only need to stay readable with no horizontal scroll (§8).

## 2. Design tokens (IBM Carbon values, no Carbon components)
Copy this block to the top of `web/style.css`. **Styles may only use these variables**: no new colours, font sizes or spacing values.

```css
:root{
  color-scheme: light dark;
  /* Colour: Carbon g10 (light) / g100 (dark) */
  --background:     light-dark(#f4f4f4, #161616);
  --layer:          light-dark(#ffffff, #262626);  /* evidence panel, hovered row */
  --text-primary:   light-dark(#161616, #f4f4f4);
  --text-secondary: light-dark(#525252, #c6c6c6);
  --text-helper:    light-dark(#6f6f6f, #a8a8a8);  /* headers, units, dates, muted numbers */
  --border-subtle:  light-dark(#e0e0e0, #393939);  /* decorative rules only */
  --border-strong:  light-dark(#8d8d8d, #6f6f6f);  /* tag outlines, input underline */
  --interactive:    light-dark(#0f62fe, #78a9ff);  /* the only accent = rising */
  --highlight:      light-dark(#edf5ff, #001d6c);  /* Bob insight block */
  --focus:          light-dark(#0f62fe, #ffffff);
  /* Spacing: Carbon spacing-02 … 10 (these 8 steps only) */
  --sp-02: .25rem; --sp-03: .5rem; --sp-04: .75rem; --sp-05: 1rem;
  --sp-06: 1.5rem; --sp-07: 2rem;  --sp-09: 3rem;   --sp-10: 4rem;
  /* Type: these 7 steps only */
  --t-label: .75rem;     /* 12px labels, units, table headers. Floor: nothing smaller */
  --t-body-s: .875rem;   /* 14px table cells, panel body */
  --t-body: 1rem;        /* 16px body, brief */
  --t-h3: 1.25rem;       /* 20px small headings, momentum in the table */
  --t-h2: 2rem;          /* 32px panel title */
  --t-display: clamp(2.25rem, 1.5rem + 1.5vw, 3.25rem);  /* lead entity name */
  --t-num: clamp(3.5rem, 2rem + 4vw, 5.25rem);           /* lead momentum figure */
  --sans: "IBM Plex Sans", system-ui, sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, "SF Mono", monospace;
}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
```

Contrast (WCAG, measured):

| Pair | Light | Dark |
| --- | --- | --- |
| `--text-primary` on `--background` | 16.5 | 16.5 |
| `--text-secondary` on `--background` | 7.1 | 10.6 |
| `--text-helper` on `--background` | 4.57 | 7.6 |
| `--interactive` on `--background` | 4.55 | 7.7 |
| `--interactive` on `--highlight` | 4.55 | 6.4 |

Rules:
- Text is at least 4.5:1. **Never dim text with `opacity`**: a noise row switches to `--text-helper` instead.
- Corner radius is 0 everywhere and there are no shadows (Carbon style, on purpose). Separation is 1px rules only.
- The only raw px values allowed are 1px, 2px and 3px (rules, focus ring, selected-row bar). Everything else uses a token.

## 3. Typography
- Text: IBM Plex Sans. **Numbers** and code-like values (`12-09`, `2.6M`): IBM Plex Mono with `font-variant-numeric: tabular-nums`.
- Fonts load from Google Fonts for now (Plex Sans 400/500/600, Plex Mono 400/500, `display=swap`). To-do before demo day: self-host them in `web/fonts/` (woff2) so the page works offline.
- Weights: 400 / 500 / 600 only. Unitless line heights: body 1.5, table 1.43, display 1.05.
- Font sizes in rem, never px. Elements that hold text get `min-block-size`, never a fixed `height`.
- Entity names, titles and Bob text are external data and may contain any script; the system fallback in `--sans` handles them.

## 4. Page structure (top to bottom)

| # | Block | Shows | Fields |
| --- | --- | --- | --- |
| 1 | Header | Left: `BobPulse`. Right: `Updated 2026-12-10 13:54 UTC` | `generated_at` |
| 2 | Daily brief | Left column: small tag "Generated by IBM Bob". Right column: the brief text (`--t-body`, `--text-secondary`, max 75ch) | `brief.text`; not rendered when null |
| 3 | Lead (left) | "Rising today" → entity name (`--t-display`, a button that opens the evidence panel) → momentum figure (`--t-num`) + state tag + source squares → one line per rising source: "+52% GitHub new repos vs usual" | Entity per §4.1; `derived.momentum`, `state`, `rising`, `change.<src>`; σ in `title` |
| 4 | Trend tiles (right) | One tile per source for the lead entity (2×2): source name + "vs usual +52%"; 8-day line; last point = yesterday, coloured `--interactive` if that source is rising; footer shows the first date and today's count + unit | `signals.<src>.series`, `cur`, `derived.change`, `rising`, `sources[].unit`, `window.days[0]` |
| 5 | Board tabs | Every `boards[]` entry with `custom: false` becomes a tab with its entity count; the last tab is "+ My field" (the `custom: true` board). First tab is selected by default | `boards[].{name,entity_ids,custom}` |
| 6 | Board table | Entities of the selected board, one per row; columns in §5 | §5 |
| 7 | Evidence panel | Opens from any row or entity name; §6 | §6 |
| 8 | Footer | One item per source, "`name` · `access`"; a source with `ok=false` is struck through with "Showing yesterday". Last item: "12-09 vs prior 7-day mean (UTC) · Algorithm 0.3" | `sources[]`, `window.cur`, `algo.version` |

Lead and trend tiles split 5 : 7. Page max width 75rem, side padding `--sp-07`.

### 4.1 Which entity leads
1. Among entities with `insight.verdict = confirmed`, the first one in `entities` order (highest momentum).
2. If none, the first entity whose verdict is not `noise`.
3. If the chosen entity has `state = steady`, the lead and the trend tiles are not shown.

### 4.2 "+ My field"
- Shows `seed` in quotes, the `feeds` list ("RSS mem0 releases"; when `status = not_fetched`, a dashed tag "Not connected"), and on the right an input for an RSS URL with an "Import" button.
- UI demo only: on submit, `preventDefault()`, add the URL to the list marked "Not connected", send no request.
- The board's table follows as usual.

## 5. Board table

| Column | Width | Content | Fields |
| --- | --- | --- | --- |
| Entity | 21% | Entity name, weight 600, a `<button>` | `name` |
| State | 10% | Text tag (below) | `derived.state` |
| Momentum | 15% | Figure (`--mono`, `--t-h3`); Bob verdict on a second line | `derived.momentum`, `insight` |
| Sources up | 8% | Four 8px squares in `sources[]` order, lit for sources in `rising`; with 2 or more lit, "Multi-source" below | `derived.rising` |
| arXiv / GitHub / PyPI / HN | 11.5% each | Source cell (below) | `signals.<src>`, `derived.*.<src>` |

- Row order = the entities of this board in their `entities` order. **No sorting in the browser.**
- Header cell: source name, unit on a second line (`sources[].unit`), `--t-label`, `--text-helper`.
- Hovered / selected row: background `--layer`; the selected row gets a 3px `--interactive` bar on the left.

**State tag** (neutral wording):

| `state` | Text | Style |
| --- | --- | --- |
| breakout | Broad rise | Solid `--interactive` fill, `--layer` text |
| building | Substance up | `--interactive` outline and text |
| buzz | Discussion up | `--border-strong` outline, `--text-secondary` text |
| steady | Steady | Same as buzz |

The tag's `title` reads "Substance +1.9σ · Hype —" (`substance_z`, `hype_z`; null as "—").

**Bob verdict** (second line under momentum, `--t-label`):
- `confirmed`: "✓ Verified by Bob n/m", where n = items in `evidence_checked` with `relevant=true` and m = all items; `--interactive`.
- `noise`: "⚠ Likely noise"; the whole row's text switches to `--text-helper` (not opacity).
- `insight` null: nothing.

**Source cell**: right-aligned; two lines of numbers on the left, a 56px sparkline on the right.
- Line 1: `signals.<src>.cur` abbreviated with `Intl.NumberFormat('en', {notation: 'compact'})` → `2.6M`, `329`.
- Line 2: `derived.change.<src>` → `+12%` / `−8%` (true minus sign). `--interactive` if the source is rising, otherwise `--text-helper`. σ in `title`.
- `low_sample = true` or `change = null`: only the muted `cur`, line 2 empty.
- `signals.<src> = null`: the cell shows "—".
- Sparkline: 8-point `<polyline>`, 1.25px `--text-helper`; last point r=2.5, `--interactive` if rising else `--text-primary`; `aria-hidden`.

## 6. Evidence panel
- Element: `<dialog popover="manual">`, **non-modal** (the table stays clickable; clicking another row swaps the content). Slides in from the right, width `min(30rem, 100vw)`, full height, background `--layer`, 1px `--text-primary` rule on its left edge.
- Close: a 48×48 "×" button top right (`aria-label="Close"`), `Esc`, or a click anywhere outside the panel (except on another entity, which swaps the content). Closing clears the selected row.
- Content, top to bottom:
  1. **Bob block** (when `insight` is not null): `--highlight` background, tag "Generated by IBM Bob" + the verdict, then `insight.summary` verbatim.
  2. State tag → entity name (`--t-h2`).
  3. Three cells: Momentum (figure) / Substance / Hype. Substance and Hype read "Rising" (z ≥ 1, `--interactive`), "Steady", or "—" (null); σ in `title`.
  4. Query terms: `aliases` joined by commas, `--t-label`.
  5. One section per source in `sources[]` order: source name on the left; sparkline + `cur` + "vs usual +52%" on the right ("—" when null). Below, `evidence.<src>[]`: the title is a link (new tab, `rel="noopener"`), second line `date`, `★ stars`, `▲ points`.
  6. Evidence Bob marked `relevant = false` (match `evidence_checked` by `url`): title struck through and `--text-helper`; second line ends with "Bob: {note}".
- All external text (titles, summary, brief, note, seed) goes in with `textContent`. **Never `innerHTML`.**

## 7. Interaction and motion
- One motion only: the evidence panel slides in / out, `translate` over 0.24s with `cubic-bezier(0, 0, .38, .9)` (Carbon productive entrance), using `@starting-style` and `transition-behavior: allow-discrete`, all inside `@media (prefers-reduced-motion: no-preference)`.
- Every clickable element: `:focus-visible { outline: 2px solid var(--focus); outline-offset: 2px }`.
- Anything clickable is a `<button>` or `<a>` (entity name, lead name, tabs, close, import). Rows may also be clickable, but the keyboard path is the button inside.
- Tabs: `role="tablist"` / `role="tab"` with `aria-selected`.
- No `alert` / `confirm`.

## 8. Narrow screens (not the focus of this build)
- Only `html` scrolls, with `overflow-x: clip`; no horizontal scrolling.
- Below 48rem: lead and trend tiles stack; the table hides the four source columns (the panel has them); the panel becomes a bottom sheet with `max-height: 85dvh`.
- Touch targets at least 44px. Not verified on a real device.

## 9. Copy (`web/copy.js`)
```js
export const COPY = {
  state: { breakout: "Broad rise", building: "Substance up", buzz: "Discussion up", steady: "Steady" },
  lead: "Rising today", momentum: "Momentum", substance: "Substance", hype: "Hype",
  sourcesUp: "Sources up", multiSource: "Multi-source",
  rising: "Rising", steady: "Steady", vsUsual: "vs usual", sigmaTip: "vs 7-day baseline",
  entity: "Entity", stateCol: "State", aliases: "Query terms",
  bob: "Generated by IBM Bob", confirmed: "✓ Verified by Bob", noise: "⚠ Likely noise",
  updated: "Updated", vsBase: "vs prior 7-day mean", algo: "Algorithm", stale: "Showing yesterday",
  addBoard: "+ My field", rss: "RSS", pending: "Not connected", addFeed: "Import",
  feedPh: "https://example.com/feed.atom", close: "Close", none: "—",
  loadError: "Couldn't load data. Refresh to try again.",
};
```

## 10. Files and tech
- `web/index.html`, `web/style.css`, `web/app.js`, `web/copy.js` (later `web/fonts/`). Plain HTML/CSS/JS: **no framework, component library or chart library**; sparklines are hand-written SVG.
- Data: `fetch('../data/latest.json')` (confirm the path on Pages at deploy time). On failure show only `COPY.loadError`.
- `<html lang="en">`, `<meta name="color-scheme" content="light dark">`; follows the system theme, no toggle.

## 11. Out of scope
2×2 quadrant charts, size comparisons between entities, σ as the main figure, auto-scrolling tickers, loading animations, sorting or scoring in the browser, hard-coded board categories, actually fetching RSS.

## 12. Open questions (for the data side)
1. The dashed 7-day-mean line in the trend tiles is computed in the browser, which breaks "zero computation". Either add `derived.baseline_mean.<src>` or drop the line.
2. Low-sample rule: MCP's arXiv is 0 today against a baseline mean of about 2, is not flagged as low sample, and shows "−100%". Should the threshold change?
3. `docs/DATA_CONTRACT.md` §4 still says Substance / Hype show as "+1.4σ" and the lead uses σ. Per the latest decision the display is "vs usual" (§1.3 here); that row of the contract needs updating.

## 13. Acceptance checklist
- [ ] Only §2 variables are used; `grep -E '#[0-9a-f]{3,6}' web/style.css` matches only inside `:root`.
- [ ] No text below 12px; no text dimmed with `opacity`.
- [ ] Every null shows "—"; when `brief` or `insight` is null its block does not exist.
- [ ] All external text inserted with `textContent`.
- [ ] Keyboard: Tab reaches entity names, tabs and the import field; Enter opens the panel; Esc closes it; the focus ring is visible.
- [ ] One 1440-wide screenshot each in light and dark.
- [ ] With `prefers-reduced-motion: reduce` the panel does not animate.
- [ ] No non-English UI text.
