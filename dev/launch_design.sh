#!/bin/zsh
# Paid design-fix runs, detached (own process session, survives the terminal), awake under caffeinate.
# Usage: dev/launch_design.sh <out dir> <launcher args...>   e.g. dev/launch_design.sh logs/design replay --smoke --spent-so-far 56.5
# run.sh can only launch its own inspect eval line, not this launcher, so this is a separate wrapper. Output: <out dir>/launch.out
cd "${0:A:h:h}" || exit 1
OUT=${1:?out dir}; shift
mkdir -p "$OUT"
perl -MPOSIX -e 'POSIX::setsid(); exec @ARGV' -- caffeinate -i dev/py.sh python dev/launch_design.py "$@" --out "$OUT" > "$OUT/launch.out" 2>&1 < /dev/null &
echo $!
