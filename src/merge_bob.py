"""Merge Bob's output (data/bob_insights.json) into data/latest.json.

Pipeline: python src/make_latest.py data/latest.json
          bob run "$(cat prompts/bob_insights.md)"      # writes data/bob_insights.json
          python src/merge_bob.py
If the Bob step fails or the file is missing, latest.json stays valid with brief/insight = null.
"""
import json, os, sys
from datetime import datetime, timezone

LATEST, BOB = "data/latest.json", "data/bob_insights.json"
d = json.load(open(LATEST))
if not os.path.exists(BOB):
    sys.exit("no Bob output; latest.json left with null insights")
b = json.load(open(BOB))
at = datetime.now(timezone.utc).isoformat(timespec="seconds")
d["brief"] = {"text": b.get("brief"), "by": "IBM Bob", "generated_at": at} if b.get("brief") else None
for e in d["entities"]:
    i = b.get("entities", {}).get(e["id"])
    e["insight"] = None if not i else {"verdict": i.get("verdict") if i.get("verdict") in ("confirmed", "noise") else None,
                                       "summary": i.get("summary"), "evidence_checked": i.get("evidence_checked", []),
                                       "by": "IBM Bob", "generated_at": at}
json.dump(d, open(LATEST, "w"), ensure_ascii=False, indent=2)
print("merged Bob insights into", LATEST)
