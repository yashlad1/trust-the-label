#!/bin/bash
# FP7 demo: which source files have my commits, and who else touched them
cd "$(dirname "$0")/.." || exit 1
git ls-files 'dev/*.py' 'src/*.py' | sort | while read -r f; do
  a=$(git log --format=%an -- "$f" | sort | uniq -c | sed 's/^ *\([0-9]*\) \(.*\)/\2 \1/')
  echo "$a" | grep -q '^yashlad1 ' || continue
  echo "$(wc -l < "$f") $f  $(echo "$a" | paste -sd, - | sed 's/,/, /g')"
done
n=0
for f in $(git ls-files 'tests/*.py'); do
  git log --format=%an -- "$f" | grep -qx yashlad1 && n=$((n+1))
done
echo "tests/ .py files with yashlad1 commits: $n"
