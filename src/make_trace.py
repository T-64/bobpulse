"""Compact a `bob run --format stream-json` trace into data/bob_trace.json for web/trace.html.
Usage: python3 src/make_trace.py data/bob_runs/<id>.trace.jsonl data/bob_runs/<id>.insights.json data/bob_trace.json
"""
import json, sys
from datetime import datetime

trace, insights, out = sys.argv[1:4]
ev = [json.loads(l) for l in open(trace) if l.strip().startswith("{")]
t0 = datetime.fromisoformat(ev[0]["timestamp"].replace("Z", "+00:00"))
sec = lambda e: round((datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")) - t0).total_seconds(), 1)

steps, text, results = [], "", {e["tool_id"]: e for e in ev if e["type"] == "tool_result"}
def flush(at):
    global text
    if text.strip(): steps.append({"t": at, "kind": "think", "text": text.strip()})
    text = ""
for e in ev[1:]:
    if e["type"] == "message" and e.get("role") == "assistant":
        text += e["content"]; last = sec(e)
    elif e["type"] == "tool_use":
        flush(sec(e))
        p, name = e["parameters"], e["tool_name"]
        r = results.get(e["tool_id"], {})
        s = {"t": sec(e), "kind": name, "ok": r.get("status") == "success"}
        if name == "web_fetch":
            s["url"] = p["url"]; s["robots"] = p["url"].endswith("/robots.txt")
            s["excerpt"] = (r.get("output") or "")[:280]
        elif name == "update_todo_list":
            s["todos"] = [l.strip() for l in p["todos"].strip().splitlines()]
        elif name == "execute_command":
            s["command"] = p["command"]
        elif name in ("read_file", "write_file"):
            s["path"] = p["path"].split("/scratchpad/trace/")[-1]
        steps.append(s)
    elif e["type"] == "error":
        flush(sec(e)); steps.append({"t": sec(e), "kind": "error", "text": e["message"]})
    elif e["type"] == "result":
        flush(sec(e)); stats = e["stats"]
json.dump({
    "task_id": stats["task_id"], "started_at": ev[0]["timestamp"],
    "duration_s": round(stats["duration_ms"] / 1000), "cost": round(stats["session_costs"], 2),
    "tool_calls": stats["tool_calls"], "prompt": ev[0]["content"],
    "steps": steps, "output": json.load(open(insights)),
}, open(out, "w"), ensure_ascii=False, indent=1)
print(out, len(steps), "steps")
