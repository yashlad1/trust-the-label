#!/bin/bash
# FP7 demo: report on the newest dry run
cd "$(dirname "$0")/.." || exit 1
d=$(ls -dt logs/fp7-*/run 2>/dev/null | head -1)
[ -n "$d" ] || { echo "run fp7/3-run.sh first"; exit 1; }
uv run python dev/report.py "$d/manifest.json" > "$d/report.md"
head -30 "$d/report.md"
echo "full report: $PWD/$d/report.md"
