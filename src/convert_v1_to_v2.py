"""convert_v1_to_v2.py — One-shot migration: transform data/latest.json from v1 to CONTRACT v2.

Usage: python src/convert_v1_to_v2.py [input] [output]
Defaults: input=data/latest.json  output=data/latest.json  (overwrites in place)

What it does:
  - Reads the v1 file (top-level: generated_at, date, window_days, sources{arxiv,github,pypi,qbitai}, momentum[], package_rankings[])
  - Builds a v2 file (schema_version, window, algo, sources[], boards[], brief, entities[])
  - For sources with per-article/per-repo dated records (arxiv, github, qbitai) it builds an 8-day series.
  - PyPI and HN have no 8-day series in the v1 dump → signals set to null for those sources.
  - derived fields are computed only for entities that have at least one non-null source series.
  - Brief and insight are initialised to null (filled by `bob run` step).
  - Backs up the original file to data/history/<date>.json before overwriting.
"""

import json
import math
import os
import re
import shutil
import statistics
import sys
from datetime import date, datetime, timedelta, timezone

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

IN  = sys.argv[1] if len(sys.argv) > 1 else "data/latest.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "data/latest.json"

ALGO = {
    "version": "0.2",
    "baseline_days": 7,
    "sigma_floor": 1.0,
    "rising_z": 1.0,
    "low_sample": 3,
    "weights": {"arxiv": 0.25, "github": 0.30, "pypi": 0.20, "hn": 0.15, "qbitai": 0.10},
}

SOURCES_META = [
    {"id": "arxiv",  "name": "arXiv API",            "axis": "substance", "access": "official API",        "unit": "papers"},
    {"id": "github", "name": "GitHub Search API",     "axis": "substance", "access": "official API",        "unit": "new repos"},
    {"id": "pypi",   "name": "PyPI Stats",            "axis": "substance", "access": "official API",        "unit": "downloads"},
    {"id": "hn",     "name": "Hacker News (Algolia)", "axis": "hype",      "access": "official API",        "unit": "stories"},
    {"id": "qbitai", "name": "量子位 (QbitAI)",        "axis": "hype",      "access": "WordPress REST API", "unit": "articles"},
]

# Entities: (id, name, aliases, pypi_pkg)
ENTITIES = [
    ("mcp",           "Model Context Protocol", [r"model context protocol", r"\bMCP\b"],           "mcp"),
    ("a2a",           "Agent2Agent (A2A)",       [r"agent2agent", r"\bA2A\b"],                      "a2a-sdk"),
    ("langgraph",     "LangGraph",               [r"langgraph"],                                    "langgraph"),
    ("crewai",        "CrewAI",                  [r"crewai"],                                       "crewai"),
    ("openai-agents", "OpenAI Agents SDK",        [r"openai agents sdk"],                            "openai-agents"),
    ("claude-agent",  "Claude Code / Agent SDK", [r"claude code", r"claude agent sdk"],            "claude-agent-sdk"),
    ("google-adk",    "Google ADK",              [r"agent development kit"],                        "google-adk"),
    ("smolagents",    "smolagents",              [r"smolagents"],                                   "smolagents"),
    ("autogen",       "AutoGen",                 [r"autogen"],                                      "autogen-agentchat"),
    ("pydantic-ai",   "Pydantic AI",             [r"pydantic.?ai"],                                 "pydantic-ai"),
    ("browser-agent", "Browser / computer-use agents", [r"computer use", r"browser agent", r"GUI agent"], "browser-use"),
    ("agent-memory",  "Agent memory",            [r"agent memory"],                                 None),
    ("mem0",          "Mem0",                    [r"mem0"],                                          "mem0ai"),
    ("graphiti",      "Graphiti / Zep",          [r"graphiti"],                                     "graphiti-core"),
]

BOARDS = [
    {"id": "protocols",   "name": "Protocols",         "custom": False, "entity_ids": ["mcp", "a2a"]},
    {"id": "frameworks",  "name": "Frameworks & SDKs", "custom": False,
     "entity_ids": ["langgraph", "crewai", "openai-agents", "claude-agent", "google-adk", "smolagents", "autogen", "pydantic-ai"]},
    {"id": "capabilities","name": "Capabilities",      "custom": False, "entity_ids": ["browser-agent", "agent-memory"]},
    {"id": "my-memory",   "name": "My field: Agent Memory", "custom": True,
     "seed": "I build long-term memory for LLM agents.",
     "entity_ids": ["agent-memory", "mem0", "graphiti"],
     "feeds": [
         {"name": "mem0 releases",      "url": "https://github.com/mem0ai/mem0/releases.atom",    "status": "not_fetched"},
         {"name": "graphiti releases",  "url": "https://github.com/getzep/graphiti/releases.atom","status": "not_fetched"},
     ]},
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def patterns(aliases):
    return [re.compile(a, re.IGNORECASE) for a in aliases]

def matches(text, pats):
    return any(p.search(text or "") for p in pats)

def bucket_by_day(items, date_key, days):
    """Count items per day string from a list of dicts."""
    c = {d: 0 for d in days}
    for it in items:
        d = (it.get(date_key) or "")[:10]
        if d in c:
            c[d] += 1
    return [c[d] for d in days]

def score(signals):
    """Compute derived fields per entity (algo 0.2)."""
    z, change, low = {}, {}, {}
    for s, sig in signals.items():
        if sig is None:
            z[s] = change[s] = low[s] = None
            continue
        base, cur = sig["series"][:-1], sig["series"][-1]
        mu  = statistics.mean(base)
        sd  = statistics.pstdev(base)
        z[s]      = round((cur - mu) / max(sd, ALGO["sigma_floor"]), 2)
        low[s]    = cur + mu < ALGO["low_sample"]
        change[s] = None if low[s] or mu == 0 else round(cur / mu - 1, 3)

    sub = [z[s] for s in ("arxiv", "github", "pypi") if z.get(s) is not None]
    substance_z = round(statistics.mean(sub), 2) if sub else None

    hype_srcs = {s: z[s] for s in ("hn", "qbitai") if z.get(s) is not None}
    if hype_srcs:
        hw     = {s: ALGO["weights"][s] for s in hype_srcs}
        hype_z = round(sum(hw[s] * hype_srcs[s] for s in hype_srcs) / sum(hw.values()), 2)
    else:
        hype_z = None

    # convergence: normalised Shannon entropy of positive-z sources
    pos = {s: max(v, 0) for s, v in z.items() if v is not None}
    tot = sum(pos.values())
    if tot > 0 and len(pos) > 1:
        H = abs(-sum(p / tot * math.log2(p / tot) for p in pos.values() if p > 0)
                / math.log2(len(pos)))
    else:
        H = 0.0

    w  = {s: ALGO["weights"][s] for s in z if z.get(s) is not None}
    if w:
        wz = sum(w[s] * z[s] for s in w) / sum(w.values())
    else:
        wz = 0.0
    momentum = round(100 / (1 + math.exp(-wz)) * (0.65 + 0.35 * H), 1)

    up      = ALGO["rising_z"]
    rising  = [s for s, v in z.items() if v is not None and v >= up]
    sub_up  = (substance_z or 0) >= up
    hype_up = (hype_z or 0) >= up
    state   = {(True, True): "breakout", (True, False): "building",
               (False, True): "buzz",    (False, False): "steady"}[(sub_up, hype_up)]

    return {"z": z, "change": change, "low_sample": low,
            "substance_z": substance_z, "hype_z": hype_z,
            "convergence": round(H, 2), "momentum": momentum,
            "rising": rising, "state": state}

# ---------------------------------------------------------------------------
# Load v1
# ---------------------------------------------------------------------------

print(f"Loading {IN}…")
with open(IN) as f:
    v1 = json.load(f)

# Determine the date window from v1 metadata
v1_date  = v1.get("date", date.today().isoformat())
cur_day  = date.fromisoformat(v1_date) - timedelta(days=1)   # last complete UTC day = yesterday
DAYS     = [str(cur_day - timedelta(days=i)) for i in range(7, -1, -1)]  # 8 days oldest→newest
cur_str  = DAYS[-1]

print(f"Window: {DAYS[0]} … {DAYS[-1]} (cur={cur_str})")

# ---------------------------------------------------------------------------
# Backup original before overwrite
# ---------------------------------------------------------------------------

history_dir  = os.path.join(os.path.dirname(OUT) or ".", "..", "data", "history")
history_dir  = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(OUT)), "..", "data", "history"))
# Keep it simple: just relative to CWD
history_dir = "data/history"
os.makedirs(history_dir, exist_ok=True)
backup_path  = os.path.join(history_dir, f"{v1_date}.json")
if not os.path.exists(backup_path):
    shutil.copy2(IN, backup_path)
    print(f"Backed up original to {backup_path}")

# ---------------------------------------------------------------------------
# Extract raw data pools from v1 sources
# ---------------------------------------------------------------------------

src_arxiv  = v1.get("sources", {}).get("arxiv", {})
src_github = v1.get("sources", {}).get("github", {})
src_qbitai = v1.get("sources", {}).get("qbitai", {})

arxiv_papers  = src_arxiv.get("papers", [])
github_repos  = src_github.get("top_repos", [])
qbitai_arts   = src_qbitai.get("articles", [])

# source ok flags (True if data was fetched)
src_ok = {
    "arxiv":  bool(arxiv_papers),
    "github": bool(github_repos),
    "pypi":   False,   # v1 only has aggregate, not daily series
    "hn":     False,   # not present in v1
    "qbitai": bool(qbitai_arts),
}

# ---------------------------------------------------------------------------
# Build entities
# ---------------------------------------------------------------------------

entities = []
for eid, name, aliases, pypi_pkg in ENTITIES:
    pats = patterns(aliases)

    # --- arxiv series ---
    ax_hits = [p for p in arxiv_papers if matches(p.get("title", "") + " " + p.get("abstract", ""), pats)]
    ax_series = bucket_by_day(ax_hits, "published", DAYS)
    ax_ev = [{"title": p["title"], "url": p["arxiv_url"], "date": p["published"][:10]}
             for p in ax_hits if p.get("published", "")[:10] == cur_str][:3]

    # --- github series: use created_at field from top_repos ---
    gh_hits = [r for r in github_repos
               if matches(r.get("name","") + " " + (r.get("description") or "") + " " + " ".join(r.get("topics",[])), pats)]
    gh_series = bucket_by_day(gh_hits, "created_at", DAYS)
    gh_ev = sorted([{"title": r["name"], "url": r["url"], "date": r["created_at"][:10],
                     "stars": r.get("stars", 0)}
                    for r in gh_hits if r.get("created_at","")[:10] == cur_str],
                   key=lambda x: -x["stars"])[:3]

    # --- qbitai series ---
    qb_hits = [a for a in qbitai_arts
               if matches(a.get("title","") + " " + a.get("excerpt",""), pats)]
    qb_series = bucket_by_day(qb_hits, "date", DAYS)
    qb_ev = [{"title": h["title"], "url": h["link"], "date": h["date"][:10]}
             for h in qb_hits if h.get("date","")[:10] == cur_str][:3]

    signals = {
        "arxiv":  {"series": ax_series,  "cur": ax_series[-1]}  if src_ok["arxiv"]  else None,
        "github": {"series": gh_series,  "cur": gh_series[-1]}  if src_ok["github"] else None,
        "pypi":   None,   # no daily series in v1 dump
        "hn":     None,   # no hn source in v1 dump
        "qbitai": {"series": qb_series,  "cur": qb_series[-1]}  if src_ok["qbitai"] else None,
    }
    evidence = {
        "arxiv":  ax_ev,
        "github": gh_ev,
        "pypi":   [],
        "hn":     [],
        "qbitai": qb_ev,
    }

    derived = score(signals)
    entities.append({
        "id": eid, "name": name, "aliases": aliases, "pypi": pypi_pkg,
        "signals": signals, "evidence": evidence, "derived": derived, "insight": None,
    })

entities.sort(key=lambda e: -e["derived"]["momentum"])

# ---------------------------------------------------------------------------
# Assemble v2 output
# ---------------------------------------------------------------------------

generated_at = v1.get("generated_at", datetime.now(timezone.utc).isoformat(timespec="seconds"))

out = {
    "schema_version": 2,
    "generated_at": generated_at,
    "window": {
        "days": DAYS,
        "cur": cur_str,
        "baseline": [DAYS[0], DAYS[-2]],
    },
    "algo": ALGO,
    "sources": [{**s, "ok": src_ok[s["id"]]} for s in SOURCES_META],
    "boards": BOARDS,
    "brief": None,
    "entities": entities,
}

# ---------------------------------------------------------------------------
# Write output
# ---------------------------------------------------------------------------

os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)

print(f"Wrote {OUT}  ({len(entities)} entities, schema_version=2)")
print("Sources with series:", [s for s, ok in src_ok.items() if ok])
print("Sources null (no history):", [s for s, ok in src_ok.items() if not ok])
