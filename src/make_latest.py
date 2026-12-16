"""BobPulse reference pipeline: fetch 8 daily counts per entity per source, score, write latest.json (contract v2).

Usage: GITHUB_TOKEN=... python src/make_latest.py data/latest.json
Scoring lives in src/scoring.py (algo 0.3). See docs/DATA_CONTRACT.md.
"""
import json, math, os, re, statistics, sys, time
from datetime import datetime, timedelta, timezone
import xml.etree.ElementTree as ET
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scoring import ALGO, score  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else "data/latest.json"
UA = {"User-Agent": "bobpulse-trend-dashboard/0.2 (hackathon)"}
GH_TOKEN = os.environ.get("GITHUB_TOKEN", "")

# id, name, aliases (quoted = exact phrase), pypi package
ENTITIES = [
    ("mcp", "Model Context Protocol", ['"model context protocol"', "MCP"], "mcp"),
    ("a2a", "Agent2Agent (A2A)", ['"agent2agent"', '"A2A protocol"'], "a2a-sdk"),
    ("langgraph", "LangGraph", ["langgraph"], "langgraph"),
    ("crewai", "CrewAI", ["crewai"], "crewai"),
    ("openai-agents", "OpenAI Agents SDK", ['"openai agents sdk"'], "openai-agents"),
    ("claude-agent", "Claude Code / Agent SDK", ['"claude code"', '"claude agent sdk"'], "claude-agent-sdk"),
    ("google-adk", "Google ADK", ['"agent development kit"'], "google-adk"),
    ("smolagents", "smolagents", ["smolagents"], "smolagents"),
    ("autogen", "AutoGen", ["autogen"], "autogen-agentchat"),
    ("pydantic-ai", "Pydantic AI", ['"pydantic ai"'], "pydantic-ai"),
    ("browser-agent", "Browser / computer-use agents", ['"computer use"', '"browser agent"', '"GUI agent"'], "browser-use"),
    ("agent-memory", "Agent memory", ['"agent memory"'], None),
    ("mem0", "Mem0", ["mem0"], "mem0ai"),
    ("graphiti", "Graphiti / Zep", ["graphiti"], "graphiti-core"),
]

# Boards (板块): grouping is data, not frontend code. custom=True boards are user-defined;
# their feeds are a UI demo only (status "not_fetched") in this version.
BOARDS = [
    {"id": "protocols", "name": "Protocols", "custom": False, "entity_ids": ["mcp", "a2a"]},
    {"id": "frameworks", "name": "Frameworks & SDKs", "custom": False,
     "entity_ids": ["langgraph", "crewai", "openai-agents", "claude-agent", "google-adk", "smolagents", "autogen", "pydantic-ai"]},
    {"id": "capabilities", "name": "Capabilities", "custom": False, "entity_ids": ["browser-agent", "agent-memory"]},
    {"id": "my-memory", "name": "My field: Agent Memory", "custom": True,
     "seed": "I build long-term memory for LLM agents.",
     "entity_ids": ["agent-memory", "mem0", "graphiti"],
     "feeds": [
         {"name": "mem0 releases", "url": "https://github.com/mem0ai/mem0/releases.atom", "status": "not_fetched"},
         {"name": "graphiti releases", "url": "https://github.com/getzep/graphiti/releases.atom", "status": "not_fetched"},
     ]},
]

ALGO = {"version": "0.2", "baseline_days": 7, "sigma_floor": 1.0, "rising_z": 1.0, "low_sample": 3,
        "weights": {"arxiv": 0.25, "github": 0.30, "pypi": 0.20, "hn": 0.15, "qbitai": 0.10}}
SOURCES = [
    {"id": "arxiv",  "name": "arXiv API",            "axis": "substance", "access": "official API",        "unit": "papers"},
    {"id": "github", "name": "GitHub Search API",     "axis": "substance", "access": "official API",        "unit": "new repos"},
    {"id": "pypi",   "name": "PyPI Stats",            "axis": "substance", "access": "official API",        "unit": "downloads"},
    {"id": "hn",     "name": "Hacker News (Algolia)", "axis": "hype",      "access": "official API",        "unit": "stories"},
    {"id": "qbitai", "name": "量子位 (QbitAI)",        "axis": "hype",      "access": "WordPress REST API", "unit": "articles"},
]

now = datetime.now(timezone.utc)
cur_day = now.date() - timedelta(days=1)                       # last complete UTC day
DAYS = [cur_day - timedelta(days=i) for i in range(7, -1, -1)]  # 8 days, oldest -> newest
DS = [str(d) for d in DAYS]

def day_ts(d, end=False):
    return int(datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp()) + (86399 if end else 0)

def get(url, **kw):
    for i in range(5):
        r = requests.get(url, headers={**UA, **kw.pop("headers", {})}, timeout=90, **kw)
        if r.status_code == 200:
            return r
        print(f"  retry {r.status_code} {url[:60]}", file=sys.stderr)
        time.sleep(8 * (i + 1))
    r.raise_for_status()

def bucket(items):
    c = {d: 0 for d in DS}
    for it in items:
        if it["date"] in c:
            c[it["date"]] += 1
    return [c[d] for d in DS]

def patterns(aliases):
    return [re.compile(r"\b" + re.escape(a.strip('"')) + r"\b", re.I) for a in aliases]

# ---------- arXiv: one batch for all entities, match locally ----------
A = "{http://www.w3.org/2005/Atom}"
_arxiv = None
def arxiv_papers():
    global _arxiv
    if _arxiv is None:
        sq = ('(all:agent OR all:agents OR all:agentic OR all:"model context protocol" OR all:autogen OR all:langgraph '
              'OR all:crewai OR all:smolagents OR all:"claude code" OR all:"computer use" OR all:A2A OR all:"agent development kit") '
              f'AND submittedDate:[{DAYS[0]:%Y%m%d}0000 TO {DAYS[-1]:%Y%m%d}2359]')
        papers, start = [], 0
        while True:
            r = get("https://export.arxiv.org/api/query", params={"search_query": sq, "start": start, "max_results": 500,
                                                                 "sortBy": "submittedDate", "sortOrder": "descending"})
            root = ET.fromstring(r.content)
            es = root.findall(A + "entry")
            papers += [{"title": " ".join(e.find(A + "title").text.split()),
                        "text": " ".join((e.find(A + "title").text + " " + e.find(A + "summary").text).split()),
                        "url": e.find(A + "id").text.replace("http://", "https://"),
                        "date": e.find(A + "published").text[:10]} for e in es]
            total = int(root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults").text)
            start += len(es)
            if not es or start >= total:
                break
            time.sleep(4)
        _arxiv = papers  # set only after a complete fetch, so a failure never becomes zeros
        print(f"arxiv: {len(_arxiv)} papers in 8 days", file=sys.stderr)
    return _arxiv

def fetch_arxiv(e):
    pats = patterns(e["aliases"])
    hits = [p for p in arxiv_papers() if any(pt.search(p["text"]) for pt in pats)]
    ev = [{k: p[k] for k in ("title", "url", "date")} for p in hits if p["date"] == DS[-1]][:3]
    return bucket(hits), ev

# ---------- GitHub: one count query per alias per day ----------
def fetch_github(e):
    series, ev = [0] * len(DS), []
    for al in e["aliases"]:
        for i, d in enumerate(DS):
            r = get("https://api.github.com/search/repositories",
                    params={"q": f"{al} in:name,description,topics created:{d}", "sort": "stars", "order": "desc",
                            "per_page": 3 if i == len(DS) - 1 else 1},
                    headers={"Authorization": f"Bearer {GH_TOKEN}"} if GH_TOKEN else {})
            js = r.json()
            series[i] += js["total_count"]
            if i == len(DS) - 1:
                ev += [{"title": it["full_name"], "url": it["html_url"], "date": d, "stars": it["stargazers_count"]}
                       for it in js["items"]]
            time.sleep(2.1 if GH_TOKEN else 6.5)
    return series, sorted(ev, key=lambda x: -x["stars"])[:3]

# ---------- Hacker News: one query per alias over 8 days, bucket locally ----------
def fetch_hn(e):
    pats, items = patterns(e["aliases"]), {}
    for al in e["aliases"]:
        r = get("https://hn.algolia.com/api/v1/search", params={
            "query": al.strip('"'), "tags": "story", "hitsPerPage": 1000, "typoTolerance": "false",
            "queryType": "prefixNone", "restrictSearchableAttributes": "title",
            "numericFilters": f"created_at_i>={day_ts(DAYS[0])},created_at_i<={day_ts(DAYS[-1], True)}"})
        for h in r.json()["hits"]:
            if h.get("title") and any(pt.search(h["title"]) for pt in pats):
                items[h["objectID"]] = {"title": h["title"], "url": f"https://news.ycombinator.com/item?id={h['objectID']}",
                                        "date": h["created_at"][:10], "points": h.get("points") or 0}
    its = list(items.values())
    return bucket(its), sorted([i for i in its if i["date"] == DS[-1]], key=lambda x: -x["points"])[:3]

# ---------- QbitAI: batch-fetch 8 days, match entity aliases locally ----------
_qbitai_articles = None
def _qbitai_all():
    """Fetch all QbitAI Agentic-AI articles for the 8-day window (cached)."""
    global _qbitai_articles
    if _qbitai_articles is not None:
        return _qbitai_articles
    import html as _html
    UA_BROWSER = {"User-Agent": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                                 "AppleWebKit/537.36 (KHTML, like Gecko) "
                                 "Chrome/131.0.0.0 Safari/537.36"),
                  "Accept": "application/json"}
    since = f"{DAYS[0].isoformat()}T00:00:00"
    articles, page = [], 1
    while page <= 10:
        r = requests.get("https://www.qbitai.com/wp-json/wp/v2/posts",
                         params={"per_page": 50, "page": page, "_fields": "id,date,title,link,excerpt",
                                 "after": since, "orderby": "date", "order": "desc"},
                         headers=UA_BROWSER, timeout=15)
        if r.status_code in (400, 404):
            break
        r.raise_for_status()
        posts = r.json()
        if not posts:
            break
        for p in posts:
            title = p.get("title", {}).get("rendered", "")
            excerpt = re.sub(r"<[^>]+>", "", p.get("excerpt", {}).get("rendered", "")).strip()
            articles.append({"title": _html.unescape(title),
                              "url": p.get("link", ""),
                              "date": p.get("date", "")[:10],
                              "excerpt": _html.unescape(excerpt)[:200]})
        if len(posts) < 50:
            break
        page += 1
        time.sleep(1.5)
    _qbitai_articles = articles
    print(f"qbitai: {len(_qbitai_articles)} articles in 8 days", file=sys.stderr)
    return _qbitai_articles

def fetch_qbitai(e):
    pats = patterns(e["aliases"])
    hits = [a for a in _qbitai_all()
            if any(pt.search(a["title"]) or pt.search(a["excerpt"]) for pt in pats)]
    ev = [{"title": h["title"], "url": h["url"], "date": h["date"]}
          for h in hits if h["date"] == DS[-1]][:3]
    return bucket(hits), ev

# ---------- PyPI: daily series ----------
def fetch_pypi(e):
    if not e["pypi"]:
        return None, []
    r = get(f"https://pypistats.org/api/packages/{e['pypi']}/overall", params={"mirrors": "false"})
    s = {x["date"]: x["downloads"] for x in r.json()["data"] if x["category"] == "without_mirrors"}
    time.sleep(1)
    return [s.get(d, 0) for d in DS], [{"title": e["pypi"], "url": f"https://pypi.org/project/{e['pypi']}/", "date": DS[-1]}]

FETCH = {"arxiv": fetch_arxiv, "github": fetch_github, "pypi": fetch_pypi, "hn": fetch_hn, "qbitai": fetch_qbitai}

# ---------- scoring (algo 0.2) ----------
def score(signals):
    z, change, low = {}, {}, {}
    for s, sig in signals.items():
        if sig is None:
            z[s] = change[s] = low[s] = None
            continue
        base, cur = sig["series"][:-1], sig["series"][-1]
        mu, sd = statistics.mean(base), statistics.pstdev(base)
        z[s] = round((cur - mu) / max(sd, ALGO["sigma_floor"]), 2)
        low[s] = cur + mu < ALGO["low_sample"]
        change[s] = None if low[s] or mu == 0 else round(cur / mu - 1, 3)
    sub = [z[s] for s in ("arxiv", "github", "pypi") if z[s] is not None]
    substance_z = round(statistics.mean(sub), 2) if sub else None
    # hype_z: weighted average of hn and qbitai (proportional to their algo weights)
    hype_srcs = {s: z[s] for s in ("hn", "qbitai") if z.get(s) is not None}
    if hype_srcs:
        hw = {s: ALGO["weights"][s] for s in hype_srcs}
        hype_z = round(sum(hw[s] * hype_srcs[s] for s in hype_srcs) / sum(hw.values()), 2)
    else:
        hype_z = None
    # convergence: normalized Shannon entropy of the positive z mass across available sources
    pos = {s: max(v, 0) for s, v in z.items() if v is not None}
    tot = sum(pos.values())
    if tot > 0 and len(pos) > 1:
        H = abs(-sum(p / tot * math.log2(p / tot) for p in pos.values() if p > 0) / math.log2(len(pos)))
    else:
        H = 0.0
    w = {s: ALGO["weights"][s] for s in z if z[s] is not None}
    wz = sum(w[s] * z[s] for s in w) / sum(w.values())
    momentum = round(100 / (1 + math.exp(-wz)) * (0.65 + 0.35 * H), 1)
    up = ALGO["rising_z"]
    rising = [s for s, v in z.items() if v is not None and v >= up]
    sub_up, hype_up = (substance_z or 0) >= up, (hype_z or 0) >= up
    state = {(True, True): "breakout", (True, False): "building", (False, True): "buzz", (False, False): "steady"}[(sub_up, hype_up)]
    return {"z": z, "change": change, "low_sample": low, "substance_z": substance_z, "hype_z": hype_z,
            "convergence": round(H, 2), "momentum": momentum, "rising": rising, "state": state}

entities, ok = [], {s["id"]: True for s in SOURCES}
for eid, name, aliases, pkg in ENTITIES:
    e = {"id": eid, "name": name, "aliases": aliases, "pypi": pkg, "signals": {}, "evidence": {}}
    for s, fn in FETCH.items():
        try:
            series, ev = fn(e)
            e["signals"][s] = None if series is None else {"series": series, "cur": series[-1]}
            e["evidence"][s] = ev
        except Exception as ex:
            print(f"  ! {eid}/{s}: {ex}", file=sys.stderr)
            e["signals"][s], e["evidence"][s], ok[s] = None, [], False
    e["derived"] = score(e["signals"])
    e["insight"] = None  # filled by the Bob step (bob run), see docs/DATA_CONTRACT.md
    print(eid, {s: (v["series"] if v else None) for s, v in e["signals"].items()}, file=sys.stderr)
    entities.append(e)

entities.sort(key=lambda e: -(e["derived"]["momentum"] or 0))
out = {"schema_version": 2, "generated_at": now.isoformat(timespec="seconds"),
       "window": {"days": DS, "cur": DS[-1], "baseline": [DS[0], DS[-2]]},
       "algo": ALGO, "sources": [{**s, "ok": ok[s["id"]]} for s in SOURCES],
       "boards": BOARDS, "brief": None, "entities": entities}
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=2)
print("wrote", OUT, file=sys.stderr)
