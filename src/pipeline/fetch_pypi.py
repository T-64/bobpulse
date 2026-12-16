"""
fetch_pypi.py — Pull weekly download counts from PyPI Stats API.

Endpoint: https://pypistats.org/api/packages/<pkg>/recent
Compliance: Official public API, no authentication required, no ToS restrictions.
Data updates: daily.
"""

import time
from datetime import datetime, timezone

import requests

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

BASE_URL = "https://pypistats.org/api/packages/{pkg}/recent"
REQUEST_DELAY = 1.0  # polite delay; API has no published rate limit

# Tracked packages — Agentic AI ecosystem from IDEA.md / insight.md
TRACKED_PACKAGES = [
    "mcp",               # Model Context Protocol (Anthropic) — 9800万/wk
    "langgraph",         # LangChain multi-agent graph — 1520万/wk
    "openai-agents",     # OpenAI Agents SDK — 440万/wk
    "crewai",            # CrewAI multi-agent — 58万/wk
    "smolagents",        # HuggingFace lightweight agents — 17万/wk
    "autogen-agentchat", # Microsoft AutoGen — 13万/wk
    "pydantic-ai",       # Pydantic AI agents (rising)
    "agentscope",        # Alibaba ModelScope AgentScope
    "phidata",           # Phidata agentic framework
    "llama-index",       # LlamaIndex (RAG + agents)
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _fetch_package(pkg: str) -> dict:
    """
    Fetch recent download stats for a single package.
    Returns {"last_day": N, "last_week": N, "last_month": N} or zeros on failure.
    """
    url = BASE_URL.format(pkg=pkg)
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 404:
            # Package doesn't exist in PyPI Stats yet
            return {"last_day": 0, "last_week": 0, "last_month": 0}
        resp.raise_for_status()
        data = resp.json().get("data", {})
        return {
            "last_day":   data.get("last_day", 0),
            "last_week":  data.get("last_week", 0),
            "last_month": data.get("last_month", 0),
        }
    except Exception as exc:
        print(f"[PyPI] Failed to fetch {pkg}: {exc}")
        return {"last_day": 0, "last_week": 0, "last_month": 0}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def fetch() -> dict:
    """
    Fetch PyPI weekly download counts for all tracked Agentic AI packages.

    Returns:
    {
        "source": "pypi",
        "fetched_at": "<ISO>",
        "packages": {
            "mcp":               {"last_day": N, "last_week": 98000000, "last_month": N},
            "langgraph":         {"last_day": N, "last_week": 15200000, "last_month": N},
            ...
        }
    }
    """
    packages: dict[str, dict] = {}
    for pkg in TRACKED_PACKAGES:
        print(f"[PyPI] Fetching {pkg}…")
        packages[pkg] = _fetch_package(pkg)
        time.sleep(REQUEST_DELAY)

    return {
        "source": "pypi",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "packages": packages,
    }


if __name__ == "__main__":
    import json
    result = fetch()
    print(json.dumps(result, indent=2))
