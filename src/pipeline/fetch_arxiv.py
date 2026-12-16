"""
fetch_arxiv.py — Pull Agentic AI paper counts from arXiv API.

Endpoint: https://export.arxiv.org/api/query
Rate limit: ≤1 request / 3 seconds (official guideline)
Compliance: robots.txt forbids scraping, but official API is explicitly allowed.
            Aligns with § 44b UrhG (German TDM exception) and GDPR data minimisation.
"""

import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

import requests

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

BASE_URL = "https://export.arxiv.org/api/query"
REQUEST_DELAY = 3.5  # seconds between requests (> 1 req/3s guideline)

# Core Agentic AI search terms
CORE_QUERY = '(ti:"agentic AI" OR ti:"LLM agent" OR ti:"multi-agent" OR ti:"autonomous agent" OR abs:"agentic")'

# Regional affiliation sub-queries (AND-combined with CORE_QUERY per call)
REGION_FILTERS = {
    "cn": 'affiliation:(Alibaba OR Tsinghua OR Peking OR ByteDance OR DeepSeek OR Huawei OR Tencent OR Baichuan OR MiniMax OR Zhipu OR "Chinese Academy")',
    "us": 'affiliation:(OpenAI OR Anthropic OR Google OR Microsoft OR Meta OR NVIDIA OR Amazon OR Cohere OR Stanford OR MIT OR Berkeley OR CMU)',
    "eu": 'affiliation:(Mistral OR "Aleph Alpha" OR LAION OR Kyutai OR "Max Planck" OR ETH OR EPFL OR Oxford OR Cambridge OR "H2O" OR INRIA)',
}

NS = "http://www.w3.org/2005/Atom"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _date_range_filter(window_days: int) -> str:
    """Return arXiv submittedDate range string for the last N days."""
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=window_days)
    # arXiv date format: YYYYMMDDHHMMSS
    fmt = "%Y%m%d%H%M%S"
    return f"submittedDate:[{start.strftime(fmt)} TO {now.strftime(fmt)}]"


NS_ARXIV = "http://arxiv.org/schemas/atom"


def _query(search_query: str, max_results: int = 1,
           retries: int = 3) -> tuple[int, list]:
    """
    Query arXiv API. Returns (total_count, entries_list).
    entries_list is empty when max_results=1 (count-only mode).
    """
    params = {
        "search_query": search_query,
        "start": 0,
        "max_results": max_results,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
    }
    for attempt in range(retries):
        try:
            resp = requests.get(BASE_URL, params=params, timeout=20)
            resp.raise_for_status()
            root = ET.fromstring(resp.text)
            total_el = root.find(f"{{{NS}}}totalResults")
            total = int(total_el.text) if total_el is not None else 0
            entries = root.findall(f"{{{NS}}}entry")
            return total, entries
        except Exception as exc:
            print(f"[arXiv] attempt {attempt+1}/{retries} failed: {exc}")
            if attempt < retries - 1:
                time.sleep(REQUEST_DELAY * 2)
    return 0, []


def _parse_entry(entry) -> dict:
    """Extract all useful fields from a single arXiv Atom entry element."""
    def text(tag, ns=NS):
        el = entry.find(f"{{{ns}}}{tag}")
        return el.text.strip() if el is not None and el.text else ""

    # Authors + affiliations
    authors = []
    for author_el in entry.findall(f"{{{NS}}}author"):
        name_el = author_el.find(f"{{{NS}}}name")
        affil_el = author_el.find(f"{{{NS_ARXIV}}}affiliation")
        authors.append({
            "name":        name_el.text.strip() if name_el is not None and name_el.text else "",
            "affiliation": affil_el.text.strip() if affil_el is not None and affil_el.text else "",
        })

    # Categories
    categories = [
        el.attrib.get("term", "")
        for el in entry.findall(f"{{{NS}}}category")
    ]
    primary_cat_el = entry.find(f"{{{NS_ARXIV}}}primary_category")
    primary_category = primary_cat_el.attrib.get("term", "") if primary_cat_el is not None else ""

    # arXiv ID (strip URL prefix)
    raw_id = text("id")
    arxiv_id = raw_id.split("/abs/")[-1] if "/abs/" in raw_id else raw_id

    # PDF link
    pdf_url = ""
    for link_el in entry.findall(f"{{{NS}}}link"):
        if link_el.attrib.get("title") == "pdf":
            pdf_url = link_el.attrib.get("href", "")
            break

    return {
        "arxiv_id":        arxiv_id,
        "title":           text("title").replace("\n", " "),
        "abstract":        text("summary")[:400].replace("\n", " "),
        "authors":         authors[:8],           # cap at 8 to limit payload
        "affiliations":    list({a["affiliation"] for a in authors if a["affiliation"]})[:6],
        "published":       text("published"),      # ISO 8601
        "updated":         text("updated"),
        "primary_category": primary_category,
        "categories":      categories[:6],
        "pdf_url":         pdf_url,
        "arxiv_url":       f"https://arxiv.org/abs/{arxiv_id}",
        "comment":         text("comment", NS_ARXIV),
        "journal_ref":     text("journal_ref", NS_ARXIV),
    }


def _query_count(search_query: str, retries: int = 3) -> int:
    """Backward-compatible count-only query."""
    total, _ = _query(search_query, max_results=1, retries=retries)
    return total


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def fetch(window_days: int = 7, max_papers: int = 50) -> dict:
    """
    Fetch Agentic AI paper counts AND entity list from arXiv.

    Returns a dict:
    {
        "source": "arxiv",
        "fetched_at": "<ISO>",
        "window_days": 7,
        "total": 142,
        "by_region": {"cn": 38, "us": 61, "eu": 21, "other": 22},
        "papers": [
            {
                "arxiv_id": "2412.xxxxx",
                "title": "...",
                "abstract": "...",        # first 400 chars
                "authors": [{"name": "...", "affiliation": "..."}],
                "affiliations": ["UIUC", "MIT"],   # deduplicated
                "published": "2026-12-09T...",
                "primary_category": "cs.AI",
                "categories": ["cs.AI", "cs.MA"],
                "pdf_url": "https://arxiv.org/pdf/...",
                "arxiv_url": "https://arxiv.org/abs/...",
                "comment": "NeurIPS 2026 Oral",
                "journal_ref": ""
            },
            ...
        ]
    }
    """
    date_filter = _date_range_filter(window_days)
    total_query = f"{CORE_QUERY} AND {date_filter}"

    # Fetch papers + count in one request
    print(f"[arXiv] Querying top {max_papers} papers (window={window_days}d)…")
    total, entries = _query(total_query, max_results=max_papers)
    papers = [_parse_entry(e) for e in entries]
    time.sleep(REQUEST_DELAY)

    # Per-region counts (count-only, no entry parsing needed)
    by_region: dict[str, int] = {}
    for region, affil_filter in REGION_FILTERS.items():
        region_query = f"{CORE_QUERY} AND {affil_filter} AND {date_filter}"
        print(f"[arXiv] Querying region={region}…")
        by_region[region] = _query_count(region_query)
        time.sleep(REQUEST_DELAY)

    known_sum = sum(by_region.values())
    by_region["other"] = max(0, total - known_sum)

    return {
        "source":      "arxiv",
        "fetched_at":  datetime.now(timezone.utc).isoformat(),
        "window_days": window_days,
        "total":       total,
        "by_region":   by_region,
        "papers":      papers,
    }


if __name__ == "__main__":
    import json
    result = fetch(window_days=7)
    print(json.dumps(result, indent=2))
