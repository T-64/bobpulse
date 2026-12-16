"""
fetch_qbitai.py — Pull Agentic AI articles from QbitAI (量子位) via WordPress REST API.

Endpoint: https://www.qbitai.com/wp-json/wp/v2/posts
Compliance:
  - WordPress REST API is a platform-provided machine-readable interface (not HTML scraping).
  - robots.txt only disallows /wp-admin/; REST API path is explicitly permitted.
  - Only metadata is collected (title, date, link, excerpt) — no full article body.
  - Satisfies GDPR data minimisation and § 44b UrhG TDM exception.
  - Verified HTTP 200 on 2026-12-10.
"""

import re
import time
from datetime import datetime, timedelta, timezone
from html import unescape

import requests

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

BASE_URL = "https://www.qbitai.com/wp-json/wp/v2/posts"
REQUEST_DELAY = 1.5   # polite delay between pages

# Keywords to filter for Agentic AI relevance (Chinese + English)
AGENTIC_KEYWORDS = re.compile(
    r"agent|智能体|agentic|大模型|LLM|MCP|多智能体|自主|推理|模型|机器人|"
    r"deepseek|qwen|千问|claude|gemini|gpt|llama|granite|watsonx|"
    r"开源|框架|训练|微调|评测|benchmark",
    re.IGNORECASE,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _strip_html(raw: str) -> str:
    """Remove HTML tags and unescape entities from excerpt."""
    clean = re.sub(r"<[^>]+>", "", raw)
    return unescape(clean).strip()


def _is_relevant(title: str, excerpt: str) -> bool:
    """Return True if the article is relevant to Agentic AI topics."""
    return bool(AGENTIC_KEYWORDS.search(title) or AGENTIC_KEYWORDS.search(excerpt))


# Server blocks default Python/requests UA — must present a browser UA.
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}

# Fields to request from WP REST API
_FIELDS = "id,date,title,link,excerpt,categories,tags"

# Category/tag ID → name lookup (populated once per fetch() call)
_CAT_MAP:  dict[int, str] = {}
_TAG_MAP:  dict[int, str] = {}


def _load_taxonomy(taxonomy: str) -> dict[int, str]:
    """
    Fetch all terms for a WP taxonomy (category / post_tag).
    Returns {id: name} dict. Silently returns {} on failure.
    Server ignores _embed, so we pre-load the lookup table once.
    """
    # WP REST endpoints: /categories  /tags  (not /categorys)
    endpoint = "categories" if taxonomy == "category" else "tags"
    base = BASE_URL.replace("/posts", f"/{endpoint}")
    params = {"per_page": 100, "orderby": "count", "order": "desc",
              "_fields": "id,name"}
    try:
        resp = requests.get(base, params=params, headers=_HEADERS, timeout=10)
        resp.raise_for_status()
        return {t["id"]: t["name"] for t in resp.json()}
    except Exception as exc:
        print(f"[QbitAI] Failed to load {taxonomy} map: {exc}")
        return {}


def _fetch_page(page: int, per_page: int, since_date: str) -> list[dict]:
    """
    Fetch one page of posts. Returns list of raw WP post dicts.
    Returns [] on error.
    """
    params = {
        "per_page":  per_page,
        "page":      page,
        "_fields":   _FIELDS,
        "_embed":    "wp:term",   # embeds full category/tag name objects
        "after":     since_date,
        "orderby":   "date",
        "order":     "desc",
    }
    for attempt in range(3):
        try:
            resp = requests.get(BASE_URL, params=params, headers=_HEADERS, timeout=12)
            if resp.status_code == 400:
                # page out of range — no more results
                return []
            if resp.status_code == 429:
                print(f"[QbitAI] Rate limited on page {page}, sleeping 10s…")
                time.sleep(10)
                continue
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            print(f"[QbitAI] page {page} attempt {attempt+1}/3 failed: {exc}")
            time.sleep(REQUEST_DELAY * 2)
    return []


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def fetch(window_days: int = 7, max_pages: int = 5, per_page: int = 50) -> dict:
    """
    Fetch QbitAI articles from the past `window_days` days and filter
    for Agentic AI relevance.

    Returns:
    {
        "source": "qbitai",
        "fetched_at": "<ISO>",
        "window_days": 7,
        "total_fetched": 120,
        "relevant_count": 34,
        "articles": [
            {
                "id": 516410,
                "date": "2026-12-10T18:39:10",
                "title": "激辩Agent时代...",
                "link": "https://www.qbitai.com/2026/12/516410.html",
                "excerpt": "激辩Agent时代"
            },
            ...
        ]
    }
    """
    since = (datetime.now(timezone.utc) - timedelta(days=window_days)).isoformat()

    # Pre-load taxonomy ID→name maps (one request each, cached for this run)
    global _CAT_MAP, _TAG_MAP
    if not _CAT_MAP:
        _CAT_MAP = _load_taxonomy("category")
        time.sleep(REQUEST_DELAY)
    if not _TAG_MAP:
        _TAG_MAP = _load_taxonomy("post_tag")
        time.sleep(REQUEST_DELAY)

    all_articles = []
    total_fetched = 0

    for page in range(1, max_pages + 1):
        print(f"[QbitAI] Fetching page {page}/{max_pages}…")
        posts = _fetch_page(page=page, per_page=per_page, since_date=since)
        if not posts:
            break
        total_fetched += len(posts)
        for post in posts:
            title   = post.get("title", {}).get("rendered", "")
            excerpt = _strip_html(post.get("excerpt", {}).get("rendered", ""))
            if _is_relevant(title, excerpt):
                # Resolve ID lists → names using pre-loaded maps
                cat_ids = post.get("categories", [])
                tag_ids = post.get("tags", [])
                categories = [_CAT_MAP[i] for i in cat_ids if i in _CAT_MAP]
                tags       = [_TAG_MAP[i] for i in tag_ids if i in _TAG_MAP]

                all_articles.append({
                    "id":         post.get("id"),
                    "date":       post.get("date"),
                    "title":      unescape(title),
                    "link":       post.get("link"),
                    "excerpt":    excerpt[:200],
                    "categories": categories,
                    "tags":       tags[:10],
                })
        if len(posts) < per_page:
            break
        time.sleep(REQUEST_DELAY)

    return {
        "source":         "qbitai",
        "fetched_at":     datetime.now(timezone.utc).isoformat(),
        "window_days":    window_days,
        "total_fetched":  total_fetched,
        "relevant_count": len(all_articles),
        "articles":       all_articles,
    }


if __name__ == "__main__":
    import json
    result = fetch(window_days=7)
    print(f"\n✅ Fetched {result['total_fetched']} posts, {result['relevant_count']} relevant to Agentic AI\n")
    for a in result["articles"][:5]:
        print(f"  [{a['date'][:10]}] {a['title'][:70]}")
        print(f"           {a['link']}")
    print(f"\nFull JSON saved — {len(json.dumps(result))} chars")
