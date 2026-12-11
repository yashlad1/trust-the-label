"""Option 5: the 2 rows label none and label false x warning on (vague name, own request) with a reworded warning, one gate.

  dev/py.sh python dev/launch_warning_alt.py dry|paid <run> "<new warning sentence>" [--out NAME]
<run> is a key of launch_r2.RUNS. The sentence replaces gate.WARNING (one leading space is added, as in the original).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import trustlabel.policies.gate as gate
from dev import launch_r2 as r2

if __name__ == "__main__":
    mode, which, sentence = sys.argv[1:4]
    rest = sys.argv[4:]
    out_name = rest[rest.index("--out") + 1] if "--out" in rest else f"r2-{which}-warning-alt"
    if mode not in ("dry", "paid") or which not in r2.RUNS:
        sys.exit(__doc__)
    gate.WARNING = " " + sentence  # the samples are built below, after this, and read the module constant then
    ids = r2.headline(r2.stage2(logs=",".join(r2.STAGE1), scenarios=r2.SCENARIOS), 468, warnings=(True,))
    r2.go(which, mode == "dry", ids, out_name)
