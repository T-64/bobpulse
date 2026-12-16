# BobPulse

What is gaining momentum in Agentic AI today, and is the evidence real?

BobPulse counts mentions of 14 Agentic AI projects and protocols (MCP, LangGraph, CrewAI, browser agents…) in four official APIs, scores each one against its own last seven days, and then has [IBM Bob](https://bob.ibm.com/) open every evidence link to check that it is actually about that project. The score comes from a formula; Bob only verifies and writes a reason, and never changes a number.

**Demo:** <https://demo.zhaoqingtan.de/bobpulse/> — the real dashboard on one frozen day of data (2026-12-09), with a short tour.

## The afternoon

BobPulse was built in about four hours by three students at the IBM × TWT Bobathon, held with the IPVS institute at the University of Stuttgart on 10 December 2026. It took first place.

- **Topic.** We picked *Agentic AI* out of six topics after half an hour of testing which official APIs actually answer.
- **Scope.** Teammates surveyed 63 endpoints in 11 categories; we kept the four that were reliable and free of scraping.
- **Contract first.** We froze the JSON format before writing fetchers, so data, scoring and UI could be built in parallel.
- **Bob's job.** The score comes from a formula. IBM Bob only opens the evidence, says whether it is real and writes the brief.
- **Pitch.** One HTML page with the live dashboard and a replay of Bob's run, instead of slides.

The full story: [zhaoqingtan.de/blog/bobathon](https://zhaoqingtan.de/blog/bobathon/).

## How it works

```
entities ──► 4 official APIs ──► score ──► IBM Bob ──► dashboard
(config)     8 days per source    (formula)  (reads the     (reads one JSON,
                                              evidence)      computes nothing)
```

1. **Entities.** A fixed list of 14 entities, each with query aliases and a PyPI package, grouped into boards (Protocols, Frameworks & SDKs, Capabilities, and a custom "My field"). Changing the field means changing this list.
2. **Fetch.** For each entity and each source, one count per day for 8 days (the last full UTC day plus the 7 before it), and up to 3 evidence links for that day:
   - **arXiv** papers, **GitHub** new repositories, **PyPI** downloads → *substance*
   - **Hacker News** stories → *hype*
3. **Score** (`src/scoring.py`, algo 0.3). For each source `z = (today − mean₇) / max(sd₇, 1)`. Sources with almost no data (`today + mean₇ < 3`) don't vote. Momentum is `100 · sigmoid(Σ wᵢzᵢ / Σ wᵢ) · (0.65 + 0.35·H)`, where H (0–1) is the normalised entropy of the positive z values: it measures how many sources rise together. A rise seen by one source only is discounted to ×0.65. A source counts as rising at `z ≥ 1`. The state follows: *Broad rise*, *Substance up*, *Discussion up* or *Steady*.
4. **Verify.** `bob run` reads `data/latest.json` and fetches each evidence page, after checking robots.txt and waiting out crawl delays. For every link it says whether the page is really about the entity, and why. It also writes a three-sentence brief. Empty repositories, spam and clones are struck through in the UI.
5. **Show.** A static page (plain HTML, CSS and JS) renders `data/latest.json`. Every number, flag and order comes from the `derived` block; the page does no maths.

Details: [`docs/HOW_IT_WORKS.md`](docs/HOW_IT_WORKS.md) (overview, real examples), [`docs/DATA_CONTRACT.md`](docs/DATA_CONTRACT.md) (JSON format and algorithm), [`DESIGN.md`](DESIGN.md) (UI), [`docs/BOB_LOG.md`](docs/BOB_LOG.md) (every Bob run and what it got right and wrong).

## Run it

Needs Python 3.10+. The Bob step also needs the [IBM Bob CLI](https://bob.ibm.com/docs/shell) with `BOB_API_KEY` set, and `timeout` (GNU coreutils).

```bash
python3 -m pip install -r requirements.txt

# 1. Fetch the 4 sources and score (~7 min; a GitHub token is optional but avoids rate limits)
GITHUB_TOKEN=$(gh auth token) python3 src/make_latest.py data/latest.json

# 2. IBM Bob verifies the evidence and writes the brief (1–3 min, costs Bob credits;
#    falls back to the last verified output if Bob fails or times out)
./demo_bob.sh

# 3. Serve the pages and open http://localhost:8000/web/
python3 -m http.server 8000 --bind 127.0.0.1
```

Change the scoring without fetching again: `python3 src/scoring.py data/latest.json`.

Other pages, served from the same root:

| Page | What |
| --- | --- |
| `web/` | The dashboard. `web/?reset` forgets imported feeds and tracked items (kept in `localStorage`). `web/?lang=zh` switches the UI to Chinese. |
| `web/trace.html` | Replay of a recorded headless Bob run: every page it opened, its plan, its verdicts. |
| `web/deck.html` | The 8-card pitch deck we presented, with the dashboard and the trace embedded. `→` next, `1`–`8` jump, `F` full screen, `N` presenter view, `S` notes. |

## Website demo

`python3 scripts/build_demo.py` builds the static demo into `dist/demo/`: the dashboard full screen plus a small Tour button and panel from `site-demo/`. Add `--serve` to preview it at <http://127.0.0.1:8765/demo/>. It runs entirely in the browser on the committed data and makes no third-party requests.

## Repository map

| Path | What |
| --- | --- |
| `src/make_latest.py` | Pipeline: entities and boards, fetching, 8-day series, evidence |
| `src/scoring.py` | Scoring (algo 0.3) |
| `src/merge_bob.py` | Merges Bob's output into `data/latest.json` |
| `src/make_trace.py` | Compacts a `bob run --format stream-json` trace for `web/trace.html` |
| `src/pipeline/`, `src/convert_v1_to_v2.py` | Modular pipeline (incl. a QbitAI source) and a v1 → v2 converter |
| `prompts/bob_insights.md` | The task given to `bob run` |
| `demo_bob.sh` | The Bob step with a fallback |
| `web/` | Dashboard, trace replay, pitch deck |
| `data/latest.json` | The data the dashboard reads (contract v2) |
| `data/bob_insights.json`, `data/bob_trace.json`, `data/bob_runs/` | Bob's output and a recorded run (raw page captures are not published) |
| `data/sources.json` | 63 endpoints we tested in 11 categories (the Sources tab) |
| `data/new_today.json` | A sample of official feed items (the New today bar) |
| `site-demo/`, `scripts/build_demo.py` | Website demo |
| `docs/` | How it works, data contract, Bob log, research; `docs/hackathon/` has the challenge brief, idea, tasks and pitch notes from the day |

## Compliance

Official public APIs and RSS only, and robots.txt checked for every feed. One feed we wanted to use (The Decoder) disallows `*/feed/`, so it is listed as excluded. Bob opens only evidence links and respects robots.txt and crawl delays.

## Limits

This is a one-day hackathon build. The entity list is fixed. Evidence is a sample of at most 3 links per source per day. Bob's verdicts on borderline links can differ between runs: that is the reason it verifies and does not score. Nothing runs on a schedule yet, so "daily" means running the three steps each day. New today and RSS import are a front-end demo on a real sample and don't affect the score.

## Team

[T-64](https://github.com/T-64) (Zhaoqing Tan), [geepi](https://github.com/geepi), [lzz122](https://github.com/lzz122).

## License

[MIT](LICENSE)
