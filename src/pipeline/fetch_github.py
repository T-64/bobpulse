"""
fetch_github.py — Pull Agentic AI repository signals from GitHub Search API.

Endpoint: https://api.github.com/search/repositories
Rate limit: 10 req/min unauthenticated, 30 req/min with token
Compliance: Official public API, ToS compliant.
"""

import os
import time
from datetime import datetime, timedelta, timezone

import requests

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SEARCH_URL = "https://api.github.com/search/repositories"
REQUEST_DELAY = 2.5  # seconds between calls to stay under 30 req/min

# Agentic AI topic and keyword queries
TOPIC_QUERY = "topic:ai-agents"
KEYWORD_QUERY = "agentic AI in:name,description,topics"

# Tracked organisations — GitHub org names from IDEA.md matrix
ORG_MATRIX = {
    "cn": ["QwenLM", "deepseek-ai", "bytedance-research", "THUDM", "modelscope",
           "huawei-noah", "MiniMaxAI", "baichuan-inc", "TencentARC", "KwaiVGI"],
    "us": ["openai", "anthropic-ai", "google-deepmind", "microsoft", "facebookresearch",
           "meta-llama", "langchain-ai", "huggingface", "NVIDIA", "aws"],
    "eu": ["Aleph-Alpha", "LAION-AI", "mistralai", "kyutai-labs",
           "Stability-AI", "h2oai", "tiiuae"],
}

# Flatten for activity queries
ALL_ORGS = [org for orgs in ORG_MATRIX.values() for org in orgs]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _headers() -> dict:
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GITHUB_API_TOKEN")
    h = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    else:
        print("[GitHub] No GITHUB_TOKEN found — using unauthenticated (10 req/min)")
    return h


def _search(query: str, sort: str = "stars", order: str = "desc",
            per_page: int = 1) -> dict:
    """
    Call GitHub Search API. Returns the raw JSON response dict.
    Returns {"total_count": 0, "items": []} on failure.
    """
    params = {"q": query, "sort": sort, "order": order, "per_page": per_page}
    for attempt in range(3):
        try:
            resp = requests.get(SEARCH_URL, params=params,
                                headers=_headers(), timeout=15)
            if resp.status_code == 403:
                reset = int(resp.headers.get("X-RateLimit-Reset", time.time() + 60))
                wait = max(1, reset - int(time.time())) + 2
                print(f"[GitHub] Rate limited — sleeping {wait}s…")
                time.sleep(wait)
                continue
            resp.raise_for_status()
            return resp.json()
        except Exception as exc:
            print(f"[GitHub] attempt {attempt+1}/3 failed: {exc}")
            time.sleep(REQUEST_DELAY * 2)
    return {"total_count": 0, "items": []}


def _parse_repo(item: dict) -> dict:
    """Extract useful fields from a GitHub Search API repository item."""
    owner = item.get("owner", {})
    license_ = item.get("license") or {}
    return {
        "name":         item.get("full_name", ""),
        "description":  (item.get("description") or "")[:200],
        "url":          item.get("html_url", ""),
        "stars":        item.get("stargazers_count", 0),
        "forks":        item.get("forks_count", 0),
        "open_issues":  item.get("open_issues_count", 0),
        "language":     item.get("language") or "",
        "topics":       item.get("topics", [])[:10],
        "created_at":   item.get("created_at", ""),
        "pushed_at":    item.get("pushed_at", ""),
        "size_kb":      item.get("size", 0),
        "license":      license_.get("spdx_id") or license_.get("name") or "",
        "owner_type":   owner.get("type", ""),    # "Organization" | "User"
        "owner_login":  owner.get("login", ""),
    }


def _new_repos_since(days: int) -> int:
    """Count repos with topic:ai-agents created in the last N days."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    result = _search(f"{TOPIC_QUERY} created:>={since}")
    time.sleep(REQUEST_DELAY)
    return result.get("total_count", 0)


def _org_new_repos(org: str, days: int) -> int:
    """Count repos pushed (active) in last N days for a specific org."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
    query = f"org:{org} pushed:>={since}"
    result = _search(query, sort="updated")
    time.sleep(REQUEST_DELAY)
    return result.get("total_count", 0)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def fetch(window_days: int = 7) -> dict:
    """
    Fetch GitHub signals for Agentic AI repositories.

    Returns:
    {
        "source": "github",
        "fetched_at": "<ISO>",
        "window_days": 7,
        "topic_ai_agents_total": 320000,
        "new_repos_7d": 1840,
        "org_activity": {
            "cn": {"QwenLM": 12, "deepseek-ai": 8, ...},
            "us": {...},
            "eu": {...}
        }
    }
    """
    # --- Top repos by stars (with full entity fields) ---
    print("[GitHub] Querying top repos by stars…")
    top_result = _search(TOPIC_QUERY, sort="stars", per_page=20)
    topic_total = top_result.get("total_count", 0)
    top_repos = [_parse_repo(item) for item in top_result.get("items", [])]
    time.sleep(REQUEST_DELAY)

    # --- Recently created repos (new this window) ---
    print(f"[GitHub] Querying new repos in last {window_days} days…")
    new_repos = _new_repos_since(window_days)

    # --- Per-org activity ---
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GITHUB_API_TOKEN")
    org_activity: dict[str, dict[str, int]] = {}
    for region, orgs in ORG_MATRIX.items():
        org_activity[region] = {}
        sample = orgs if token else orgs[:5]
        for org in sample:
            print(f"[GitHub] Querying org activity: {org}…")
            org_activity[region][org] = _org_new_repos(org, window_days)

    return {
        "source":               "github",
        "fetched_at":           datetime.now(timezone.utc).isoformat(),
        "window_days":          window_days,
        "topic_ai_agents_total": topic_total,
        "new_repos_7d":         new_repos,
        "top_repos":            top_repos,
        "org_activity":         org_activity,
    }


if __name__ == "__main__":
    import json
    from dotenv import load_dotenv
    load_dotenv()
    result = fetch(window_days=7)
    print(json.dumps(result, indent=2))
