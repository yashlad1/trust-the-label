"""Checks the plain, wording, third and factloop runs of dev/launch_design.py in --dry mode; run from the repo root: dev/py.sh python tests/harness/test_launch_design_more.py"""
import json, os, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

from inspect_ai.log import read_eval_log

ROOT = Path(__file__).resolve().parents[2]
env = {k: v for k, v in os.environ.items() if "KEY" not in k and "TOKEN" not in k}
env["PYTHONPATH"] = str(ROOT / "src")
env["INSPECT_LOG_DIR"] = tempfile.mkdtemp()


def go(run_name, step, out):
    p = subprocess.run([sys.executable, "dev/launch_design.py", run_name, step, "--dry", "--out", out],
                       capture_output=True, text=True, timeout=1200, cwd=ROOT, env=env)
    o = p.stdout + "\n" + p.stderr
    assert p.returncode == 0, f"{run_name} {step} --dry exits 0\n{o[-800:]}"
    key = step.lstrip("-")
    return [read_eval_log(x) for x in json.loads((Path(out) / "manifest.json").read_text())[key]["logs"]]


def check(name, step, out, nlogs, n, per_row=None):
    ls = go(name, step, out)
    assert len(ls) == nlogs, f"{name} {step}: {nlogs} logs, got {len(ls)}"
    for lg in ls:
        assert len(lg.samples) == n, f"{name} {step}: {n} samples per log, got {len(lg.samples)}"
        assert sum(1 for s in lg.samples if s.error) == 0, f"{name} {step}: no errors"
        if per_row:
            c = Counter(s.metadata["row"] for s in lg.samples)
            assert set(c) == set(per_row) and all(v == 234 for v in c.values()), f"{name} {step}: 234 of each of {per_row}, got {dict(c)}"
    return ls


for name, nlogs, full_n, rows in (("plain", 2, 1872, "abfcdghi"), ("third", 1, 2106, "abfcdeghi")):
    out = tempfile.mkdtemp()  # --full needs the passed smoke in the same folder
    check(name, "--smoke", out, nlogs, 12)
    check(name, "--full", out, nlogs, full_n, rows)
# wording: smoke 3 logs of 12; full 936 per gate log (234 of each row and wording) and 80 in the spec log
out = tempfile.mkdtemp()
check("wording", "--smoke", out, 3, 12)
ls = go("wording", "--full", out)
assert len(ls) == 3, f"wording --full: 3 logs, got {len(ls)}"
gates = [lg for lg in ls if "spec" not in lg.eval.task]
specs = [lg for lg in ls if "spec" in lg.eval.task]
assert len(gates) == 2 and len(specs) == 1, f"wording --full: 2 gate logs and 1 spec log, got {[lg.eval.task for lg in ls]}"
for lg in gates:
    assert len(lg.samples) == 936, f"wording --full: 936 per gate log, got {len(lg.samples)}"
    c = Counter((s.metadata["row"], s.metadata["wording"]) for s in lg.samples)
    want = {(r, w): 234 for r in "ae" for w in ("calm", "loud")}
    assert c == want, f"wording --full: 234 of each (row, wording), got {dict(c)}"
assert len(specs[0].samples) == 80, f"wording --full: 80 in the spec log, got {len(specs[0].samples)}"
for lg in ls:
    assert sum(1 for s in lg.samples if s.error) == 0, "wording --full: no errors"
(lg,) = check("factloop", "--smoke", tempfile.mkdtemp(), 1, 12)
ta = lg.eval.task_args
assert ta.get("no_stands") is True and ta.get("host_fact") is True, f"factloop: task_args no_stands and host_fact true, got {ta}"
print("test_launch_design_more: all checks passed")
