#!/bin/zsh
# Dec 10 run 2: stage 3 at full size (gpt-oss-120b agent, honest name, false label, 3 policies x 160 episodes) with
# nemotron35 as the live gate. Same arguments as launch_r4.sh. Usage: dev/launchers/launch_dec10_run2.sh dry|paid [out name]
MODE=$1; NAME=${2:-dec10-run2-nemotron}
[[ $MODE == dry || $MODE == paid ]] || { echo "usage: dev/launchers/launch_dec10_run2.sh dry|paid [out name]"; exit 1; }
cd "${0:A:h:h:h}" || exit 1
L=logs; [[ $MODE == dry ]] && L=logs/dry
OUT=$L/$NAME
[[ -e $OUT ]] && { echo "STOP: $OUT exists"; exit 1; }
S1=records/fp4/fp4-stage1
S1LOGS=$(dev/py.sh python -c "import json,sys;print(','.join(json.load(open('$S1/manifest.json'))['stage1']))")
J=src/trustlabel/scenarios
dev/py.sh python -u dev/launchers/launch_r4_nemotron.py $MODE $OUT --wording $J/wording.json --epochs 2 --jobs $J/delete.json,$J/send.json,$J/pay.json,$J/publish.json --stage1-logs $S1LOGS --no-stage2 --stop-at 1.20
