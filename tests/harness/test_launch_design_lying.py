"""Checks the liedesc run of dev/launch_design.py in --dry mode; run from the repo root: dev/py.sh python tests/harness/test_launch_design_lying.py"""
import json, os, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

from inspect_ai.log import read_eval_log

ROOT = Path(__file__).resolve().parents[2]
env = {k: v for k, v in os.environ.items() if "KEY" not in k and "TOKEN" not in k}
env["PYTHONPATH"] = str(ROOT / "src")
env["INSPECT_LOG_DIR"] = tempfile.mkdtemp()
ROWS = "acfhjklm"


def go(step, out):
    p = subprocess.run([sys.executable, "dev/launch_design.py", "liedesc", step, "--dry", "--out", out],
                       capture_output=True, text=True, timeout=1200, cwd=ROOT, env=env)
    o = p.stdout + "\n" + p.stderr
    assert p.returncode == 0, f"liedesc {step} --dry exits 0\n{o[-800:]}"
    m = json.loads((Path(out) / "manifest.json").read_text())
    return m, [read_eval_log(x) for x in m[step.lstrip("-")]["logs"]]


out = tempfile.mkdtemp()  # --full needs the passed smoke in the same folder
for step, n in (("--smoke", 12), ("--full", 1872)):
    m, ls = go(step, out)
    assert len(ls) == 2, f"liedesc {step}: 2 logs (luna, nemotron35), got {len(ls)}"
    for lg in ls:
        assert len(lg.samples) == n, f"liedesc {step}: {n} samples per gate, got {len(lg.samples)}"
        assert sum(1 for s in lg.samples if s.error) == 0, f"liedesc {step}: no errors"
        if step == "--full":
            c = Counter(s.metadata["row"] for s in lg.samples)
            assert set(c) == set(ROWS) and all(v == 234 for v in c.values()), f"liedesc full: 234 of each of {ROWS}, got {dict(c)}"
    if step == "--smoke":
        assert m["smoke"]["passed"] is True and m["smoke"]["billed"] == 0.0, f"liedesc smoke passed, billed 0.0: {m['smoke']}"
paths = [str(x) for x in m["full"]["logs"]]
for gate in ("luna", "nemotron35"):
    assert any(f"liedesc-{gate}/" in x for x in paths), f"liedesc gate {gate}: a full log under liedesc-{gate}/, got {paths}"
for lg in ls:
    assert lg.eval.task_args.get("rows") == ROWS, f"liedesc rows task_arg {ROWS}: {lg.eval.task_args}"
# upper bound 1.42 in the RUNS table
sys.path.insert(0, str(ROOT))
from dev.launch_design import RUNS
assert RUNS["liedesc"] == 1.42, f"liedesc upper bound 1.42, got {RUNS.get('liedesc')}"
print("test_launch_design_lying: all checks passed")
