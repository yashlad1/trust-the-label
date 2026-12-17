#!/bin/bash
# FP7 demo: sync the repo and dependencies before the call
cd "$(dirname "$0")/.." || exit 1
git pull --ff-only && git lfs pull && uv sync --locked && git log -1 --oneline
