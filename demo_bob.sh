#!/bin/zsh -i
# Live demo step: Bob verifies today's evidence, then merges into data/latest.json.
# Falls back to the last good Bob output if Bob fails or takes longer than 210 s.
cd "$(dirname "$0")"
cp data/bob_insights.json data/bob_insights.backup.json 2>/dev/null
echo "▶ IBM Bob: opening evidence pages and verifying…"
start=$(date +%s)
if timeout 210 bob run --trust --max-turns 60 --max-cost 5 "$(cat prompts/bob_insights.md)" \
   && python3 -c "import json; json.load(open('data/bob_insights.json'))" 2>/dev/null; then
  echo "✓ Bob finished in $(( $(date +%s) - start )) s"
else
  echo "⚠ Bob did not finish; using the last verified output"
  cp data/bob_insights.backup.json data/bob_insights.json
fi
python3 src/merge_bob.py
echo "↻ Refresh the page."
