#!/bin/bash
# FP7 demo: scenario check plus every plain-assert test file (8 at a time)
cd "$(dirname "$0")/.." || exit 1
echo "== scenario wording check"
uv run python -m trustlabel.scenarios.check --wording src/trustlabel/scenarios/wording.json
echo "== test files"
all=$(git ls-files 'tests/*test_*.py')
real=$(for t in $all; do [ "$(wc -l < "$t")" -gt 4 ] && echo "$t"; done)
fails=$(echo "$real" | xargs -P 8 -I{} sh -c 'uv run python {} >/dev/null 2>&1 || echo "FAIL {}"')
[ -n "$fails" ] && echo "$fails"
n=$(echo "$real" | wc -l); f=$(echo -n "$fails" | grep -c .)
echo "tests: $((n-f)) passed, $f failed, $(( $(echo "$all" | wc -l) - n )) placeholders skipped"
