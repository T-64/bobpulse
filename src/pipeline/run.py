"""
run.py — Main entrypoint for the BobPulse AI Radar data pipeline.

Orchestrates:
  1. Fetch arXiv paper counts   (fetch_arxiv)
  2. Fetch GitHub repo signals  (fetch_github)
  3. Fetch PyPI download stats  (fetch_pypi)
  4. Compute momentum scores    (score)
  5. Write data/latest.json and data/history/daily-YYYY-MM-DD.json

Usage:
    python3 src/pipeline/run.py
    python3 src/pipeline/run.py --dry-run   # skip API calls, use cached data
    python3 src/pipeline/run.py --no-github # skip GitHub (avoid rate limits)
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# Allow running as `python3 src/pipeline/run.py` from project root
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from dotenv import load_dotenv

load_dotenv()

from src.pipeline import fetch_arxiv, fetch_github, fetch_pypi, fetch_qbitai, score

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
HISTORY_DIR = DATA_DIR / "history"
LATEST_PATH = DATA_DIR / "latest.json"

DATA_DIR.mkdir(exist_ok=True)
HISTORY_DIR.mkdir(exist_ok=True)


# ---------------------------------------------------------------------------
# Idempotency lock — skip if today's data already written
# ---------------------------------------------------------------------------

def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _daily_path(date_str: str) -> Path:
    return HISTORY_DIR / f"daily-{date_str}.json"


def _already_fetched(date_str: str) -> bool:
    return _daily_path(date_str).exists()


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

def run(window_days: int = 7, skip_github: bool = False,
        dry_run: bool = False) -> dict:
    """
    Run the full pipeline and return the assembled payload.
    """
    today = _today_str()

    if not dry_run and _already_fetched(today):
        print(f"[run] Data for {today} already exists — loading from cache.")
        with open(_daily_path(today)) as f:
            return json.load(f)

    # ------------------------------------------------------------------
    # 1. Fetch
    # ------------------------------------------------------------------
    if dry_run:
        print("[run] DRY RUN — using stub data")
        arxiv_data = {
            "source": "arxiv", "fetched_at": datetime.now(timezone.utc).isoformat(),
            "window_days": window_days, "total": 142,
            "by_region": {"cn": 38, "us": 61, "eu": 21, "other": 22},
        }
        github_data = {
            "source": "github", "fetched_at": datetime.now(timezone.utc).isoformat(),
            "window_days": window_days, "topic_ai_agents_total": 320000,
            "new_repos_7d": 1840,
            "org_activity": {
                "cn": {"QwenLM": 12, "deepseek-ai": 8},
                "us": {"openai": 15, "microsoft": 10},
                "eu": {"Aleph-Alpha": 3, "mistralai": 5},
            },
        }
        pypi_data = {
            "source": "pypi", "fetched_at": datetime.now(timezone.utc).isoformat(),
            "packages": {
                "mcp":               {"last_day": 14_000_000, "last_week": 98_000_000, "last_month": 390_000_000},
                "langgraph":         {"last_day":  2_200_000, "last_week": 15_200_000, "last_month":  61_000_000},
                "openai-agents":     {"last_day":    630_000, "last_week":  4_400_000, "last_month":  17_500_000},
                "crewai":            {"last_day":     83_000, "last_week":    580_000, "last_month":   2_300_000},
                "smolagents":        {"last_day":     24_000, "last_week":    170_000, "last_month":     680_000},
                "autogen-agentchat": {"last_day":     19_000, "last_week":    130_000, "last_month":     520_000},
                "pydantic-ai":       {"last_day":     45_000, "last_week":    310_000, "last_month":   1_200_000},
                "agentscope":        {"last_day":      5_000, "last_week":     35_000, "last_month":     140_000},
                "phidata":           {"last_day":     18_000, "last_week":    125_000, "last_month":     500_000},
                "llama-index":       {"last_day":    320_000, "last_week":  2_200_000, "last_month":   8_800_000},
            },
        }
        qbitai_data = {
            "source": "qbitai", "fetched_at": datetime.now(timezone.utc).isoformat(),
            "window_days": 7, "total_fetched": 60, "relevant_count": 25,
            "articles": [
                {"id": 0, "date": "2026-12-10T18:39:10", "title": "[stub] 激辩Agent时代",
                 "link": "https://www.qbitai.com/2026/12/516410.html", "excerpt": "stub data"},
            ],
        }
    else:
        print("[run] Step 1/3 — Fetching arXiv…")
        arxiv_data = fetch_arxiv.fetch(window_days=window_days)

        if skip_github:
            print("[run] Step 2/3 — GitHub skipped (--no-github)")
            github_data = {
                "source": "github", "fetched_at": datetime.now(timezone.utc).isoformat(),
                "window_days": window_days, "topic_ai_agents_total": 0,
                "new_repos_7d": 0, "org_activity": {},
            }
        else:
            print("[run] Step 2/3 — Fetching GitHub…")
            github_data = fetch_github.fetch(window_days=window_days)

        print("[run] Step 3/3 — Fetching PyPI…")
        pypi_data = fetch_pypi.fetch()

        print("[run] Step 4/4 — Fetching QbitAI (量子位)…")
        qbitai_data = fetch_qbitai.fetch(window_days=window_days)

    # ------------------------------------------------------------------
    # 2. Score
    # ------------------------------------------------------------------
    print("[run] Scoring…")
    pypi_scores = score.score_pypi(pypi_data)
    combined_scores = score.score_combined(arxiv_data, github_data, pypi_data)

    # ------------------------------------------------------------------
    # 3. Assemble payload
    # ------------------------------------------------------------------
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "date": today,
        "window_days": window_days,
        "sources": {
            "arxiv":   arxiv_data,
            "github":  github_data,
            "pypi":    pypi_data,
            "qbitai":  qbitai_data,
        },
        "momentum": combined_scores,
        "package_rankings": pypi_scores,
    }

    # ------------------------------------------------------------------
    # 4. Write outputs
    # ------------------------------------------------------------------
    with open(LATEST_PATH, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"[run] ✅ Written: {LATEST_PATH}")

    daily_path = _daily_path(today)
    with open(daily_path, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"[run] ✅ Written: {daily_path}")

    return payload


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="BobPulse AI Radar data pipeline")
    parser.add_argument("--dry-run", action="store_true",
                        help="Use stub data instead of calling APIs")
    parser.add_argument("--no-github", action="store_true",
                        help="Skip GitHub API calls (useful when unauthenticated)")
    parser.add_argument("--window", type=int, default=7,
                        help="Lookback window in days (default: 7)")
    args = parser.parse_args()

    result = run(
        window_days=args.window,
        skip_github=args.no_github,
        dry_run=args.dry_run,
    )

    # Print summary
    print("\n── Summary ──────────────────────────────────")
    print(f"  Date:          {result['date']}")
    print(f"  arXiv papers:  {result['sources']['arxiv'].get('total', 'N/A')} (last {result['window_days']}d)")
    print(f"  GitHub repos:  {result['sources']['github'].get('topic_ai_agents_total', 'N/A')} total")
    print(f"  New repos 7d:  {result['sources']['github'].get('new_repos_7d', 'N/A')}")
    top_pkg = result["package_rankings"][0] if result["package_rankings"] else {}
    print(f"  Top PyPI pkg:  {top_pkg.get('topic','?')} ({top_pkg.get('raw_downloads_week', 0):,} downloads/wk)")
    qb = result["sources"].get("qbitai", {})
    print(f"  QbitAI 7d:     {qb.get('relevant_count', 'N/A')} relevant / {qb.get('total_fetched', 'N/A')} total articles")
    momentum = result["momentum"][0] if result["momentum"] else {}
    print(f"  Momentum score: {momentum.get('momentum_score','?')} / 100")
    print(f"  Top region:    {momentum.get('region_top','?')}")
    print("─────────────────────────────────────────────")
