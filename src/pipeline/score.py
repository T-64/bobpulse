"""
score.py — Momentum scoring engine for BobPulse AI Radar.

Implements the three-component scoring model from insight.md §III:
  1. Z-Score normalisation per source
  2. Laplace-Smoothed EWMA Velocity Ratio (3-day vs 14-day)
  3. Cross-Source Convergence Index (Shannon entropy)

For the initial MVP (single day, no historical baseline), we produce a
simplified momentum score that ranks topics/packages by relative signal
strength across sources.  Full Z-Score + EWMA calibration requires 14–30
days of historical data, which will be loaded from data/history/ once
accumulated.
"""

import math
from datetime import datetime, timezone
from typing import Any


# ---------------------------------------------------------------------------
# Sigmoid helper
# ---------------------------------------------------------------------------

def _sigmoid(x: float, k: float = 1.0) -> float:
    """Map any real value to (0, 1)."""
    return 1.0 / (1.0 + math.exp(-k * x))


# ---------------------------------------------------------------------------
# Cross-Source Convergence Index (Shannon entropy, normalised to [0,1])
# ---------------------------------------------------------------------------

def _convergence_index(source_values: list[float]) -> float:
    """
    Given a list of raw signal values per source, compute the normalised
    Shannon entropy H ∈ [0,1].  H=1 means all sources contribute equally
    (high convergence); H=0 means a single source dominates.
    """
    total = sum(source_values)
    if total == 0:
        return 0.0
    s = len(source_values)
    if s < 2:
        return 1.0
    probs = [v / total for v in source_values if v > 0]
    entropy = -sum(p * math.log2(p) for p in probs)
    max_entropy = math.log2(s)
    return entropy / max_entropy if max_entropy > 0 else 0.0


# ---------------------------------------------------------------------------
# Simple relative Z-Score (no history baseline — bootstrap mode)
# ---------------------------------------------------------------------------

def _relative_z(values: list[float]) -> list[float]:
    """
    Compute Z-scores relative to the mean/std of the provided values.
    Falls back to 0 when std=0.
    """
    if not values:
        return []
    mean = sum(values) / len(values)
    variance = sum((v - mean) ** 2 for v in values) / len(values)
    std = math.sqrt(variance) if variance > 0 else 1.0
    return [(v - mean) / std for v in values]


# ---------------------------------------------------------------------------
# Public scoring API
# ---------------------------------------------------------------------------

def score_pypi(pypi_data: dict) -> list[dict]:
    """
    Score PyPI packages by weekly download momentum.
    Returns list of scored items sorted by momentum score descending.
    """
    packages = pypi_data.get("packages", {})
    items = [(pkg, stats.get("last_week", 0)) for pkg, stats in packages.items()]
    if not items:
        return []

    names = [i[0] for i in items]
    raw_values = [float(i[1]) for i in items]

    z_scores = _relative_z(raw_values)

    results = []
    for i, name in enumerate(names):
        z = z_scores[i]
        # Single-source: convergence index not applicable, set to 0.5
        momentum = _sigmoid(z, k=0.8) * 100 * (0.65 + 0.35 * 0.5)
        results.append({
            "topic": name,
            "source": "pypi",
            "raw_downloads_week": int(raw_values[i]),
            "z_score": round(z, 3),
            "momentum_score": round(momentum, 1),
            "substance_z": round(z, 3),   # PyPI = "code adoption" = substance signal
            "hype_z": 0.0,
        })

    return sorted(results, key=lambda x: x["momentum_score"], reverse=True)


def score_combined(arxiv_data: dict, github_data: dict, pypi_data: dict) -> list[dict]:
    """
    Produce a combined multi-source momentum score for the top-level
    'Agentic AI' topic.

    With only 3 sources and 1 day of data, this is a bootstrap estimate.
    The function returns both aggregate and per-region breakdowns.
    """
    # --- Extract signals ---
    arxiv_total = float(arxiv_data.get("total", 0))
    github_new  = float(github_data.get("new_repos_7d", 0))
    pypi_top    = max(
        (s.get("last_week", 0) for s in pypi_data.get("packages", {}).values()),
        default=0.0,
    )
    # Normalise pypi to same order-of-magnitude as other counts
    pypi_norm = math.log10(pypi_top + 1)

    source_signals = [arxiv_total, github_new, pypi_norm]
    convergence = _convergence_index(source_signals)

    # Substance Z (arXiv + GitHub = hard technical signals)
    substance_signals = [arxiv_total, github_new]
    s_z_scores = _relative_z(substance_signals)
    substance_z = sum(s_z_scores) / len(s_z_scores) if s_z_scores else 0.0

    # Hype Z (PyPI adoption = community uptake / hype proxy for MVP)
    hype_z = _relative_z([pypi_norm])[0] if pypi_norm > 0 else 0.0

    combined_z = (substance_z * 0.7 + hype_z * 0.3)
    momentum = _sigmoid(combined_z, k=0.8) * 100 * (0.65 + 0.35 * convergence)

    # Regional breakdown from arXiv
    by_region = arxiv_data.get("by_region", {})
    region_top = max(
        (r for r in ["cn", "us", "eu"] if by_region.get(r, 0) > 0),
        key=lambda r: by_region.get(r, 0),
        default="unknown",
    )

    return [{
        "topic": "agentic-ai",
        "momentum_score": round(momentum, 1),
        "substance_z": round(substance_z, 3),
        "hype_z": round(hype_z, 3),
        "convergence_index": round(convergence, 3),
        "region_top": region_top,
        "region_breakdown": by_region,
        "signals": {
            "arxiv_papers_7d": int(arxiv_total),
            "github_new_repos_7d": int(github_new),
            "pypi_top_weekly": int(pypi_top),
        },
    }]


if __name__ == "__main__":
    import json
    # Quick smoke test with dummy data
    dummy_pypi = {
        "packages": {
            "mcp":               {"last_week": 98_000_000},
            "langgraph":         {"last_week": 15_200_000},
            "openai-agents":     {"last_week":  4_400_000},
            "crewai":            {"last_week":    580_000},
            "smolagents":        {"last_week":    170_000},
            "autogen-agentchat": {"last_week":    130_000},
        }
    }
    print(json.dumps(score_pypi(dummy_pypi), indent=2))
