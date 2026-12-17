#!/bin/bash
# FP7 demo: scripted stage 1, then the dry pipeline run (no model calls)
cd "$(dirname "$0")/.." || exit 1
set -e
OUT=logs/fp7-$(date +%H%M%S)
echo "== stage 1 (scripted)"
uv run python dev/scripted_stage1.py $OUT/stage1 --jobs src/trustlabel/scenarios/delete.json
echo "== pipeline (dry)"
uv run python dev/pipeline.py dry $OUT/run --jobs src/trustlabel/scenarios/delete.json --wording src/trustlabel/scenarios/wording.json --stage1-logs "$(ls -t $OUT/stage1/*.eval | head -1)"
