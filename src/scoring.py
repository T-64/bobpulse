"""BobPulse scoring, algo 0.3. Pure function of the stored 8-day series: rescoring never needs a refetch.

0.3 vs 0.2: a source with too little data that day (low_sample) does not vote. It is left out of
substance/hype, weights, convergence and `rising`, instead of pulling every average towards zero.
"""
import math, statistics

ALGO = {"version": "0.3", "baseline_days": 7, "sigma_floor": 1.0, "rising_z": 1.0, "low_sample": 3,
        "weights": {"arxiv": 0.25, "github": 0.30, "pypi": 0.25, "hn": 0.20}}
SUBSTANCE = ("arxiv", "github", "pypi")
HYPE = ("hn",)


def score(signals, algo=ALGO):
    z, change, low = {}, {}, {}
    for s, sig in signals.items():
        if sig is None:
            z[s] = change[s] = low[s] = None
            continue
        base, cur = sig["series"][:-1], sig["series"][-1]
        mu, sd = statistics.mean(base), statistics.pstdev(base)
        z[s] = round((cur - mu) / max(sd, algo["sigma_floor"]), 2)
        low[s] = cur + mu < algo["low_sample"]
        change[s] = None if low[s] or mu == 0 else round(cur / mu - 1, 3)

    voting = {s: v for s, v in z.items() if v is not None and not low[s]}  # sources with enough data
    sub = [voting[s] for s in SUBSTANCE if s in voting]
    hyp = [voting[s] for s in HYPE if s in voting]
    substance_z = round(statistics.mean(sub), 2) if sub else None
    hype_z = round(statistics.mean(hyp), 2) if hyp else None

    # convergence: normalized Shannon entropy of positive z mass across voting sources
    pos = {s: max(v, 0) for s, v in voting.items()}
    tot = sum(pos.values())
    H = 0.0
    if tot > 0 and len(pos) > 1:
        H = abs(-sum(p / tot * math.log2(p / tot) for p in pos.values() if p > 0) / math.log2(len(pos)))

    if voting:
        w = {s: algo["weights"][s] for s in voting}
        wz = sum(w[s] * voting[s] for s in w) / sum(w.values())
        momentum = round(100 / (1 + math.exp(-wz)) * (0.65 + 0.35 * H), 1)
    else:
        momentum = None

    up = algo["rising_z"]
    rising = [s for s, v in voting.items() if v >= up]
    sub_up, hype_up = (substance_z or 0) >= up, (hype_z or 0) >= up
    state = {(True, True): "breakout", (True, False): "building",
             (False, True): "buzz", (False, False): "steady"}[(sub_up, hype_up)]
    return {"z": z, "change": change, "low_sample": low, "substance_z": substance_z, "hype_z": hype_z,
            "convergence": round(H, 2), "momentum": momentum, "rising": rising, "state": state}


if __name__ == "__main__":
    # Rescore a latest.json in place: python src/scoring.py data/latest.json
    import json, sys
    path = sys.argv[1]
    d = json.load(open(path))
    for e in d["entities"]:
        e["derived"] = score(e["signals"])
    d["entities"].sort(key=lambda e: -(e["derived"]["momentum"] or 0))
    d["algo"] = ALGO
    json.dump(d, open(path, "w"), ensure_ascii=False, indent=2)
    print("rescored", path, "with algo", ALGO["version"])
