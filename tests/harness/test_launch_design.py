"""Checks dev/launch_design.py: budget_check and the paid-mode refusals; run from the repo root: dev/py.sh python tests/harness/test_launch_design.py"""
import importlib.util, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("launch_design", ROOT / "dev" / "launch_design.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
bc = mod.budget_check

# spend rule
assert bc(56.55, 0, 1.25, 59) is None, "spec 1: 56.55 + 1.25 fits under 59"
r = bc(58.0, 0, 1.25, 59)
assert r and r.startswith("STOP:"), "spec 1: 58.0 + 1.25 passes the cap, so STOP"
r = bc(56.55, 0.5, 1.25, 59, projected=1.6)
assert r and r.startswith("STOP:"), "spec 1: projected 1.6 makes need 2.40, so STOP"
assert bc(56.55, 0.01, 1.25, 59, projected=0.5) is None, "spec 1: projected 0.5 leaves need 1.25, so None"
assert bc(57.0, 0.75, 1.25, 59) is None, "spec 1: exactly equal to the cap is allowed"
r = bc(58.5, 0.25, 1.25, 59)
assert r and r.startswith("STOP:"), "spec 1: STOP message starts with STOP:"
for s in ("58.50", "0.25", "1.25", "59.00"):
    assert s in r, f"spec 1: STOP message holds {s} with 2 decimals: {r}"
r = bc(56.55, 0.5, 1.25, 59, projected=1.6)
assert "2.40" in r, f"spec 1: STOP message shows need 2.40 when projected is given: {r}"

# CLI, paid mode: must refuse before any model call
env = {k: v for k, v in os.environ.items() if "KEY" not in k and "TOKEN" not in k}
env["PYTHONPATH"] = str(ROOT / "src")


def cli(*args):
    with tempfile.TemporaryDirectory() as out:
        p = subprocess.run([sys.executable, "dev/launch_design.py", *args, "--out", out], capture_output=True,
                           text=True, timeout=60, cwd=ROOT, env=env)
        evals = [f for _, _, fs in os.walk(out) for f in fs if f.endswith(".eval")]
    return p, p.stdout + "\n" + p.stderr, evals


p, o, ev = cli("replay")
assert p.returncode != 0, "spec 1: paid mode without --spent-so-far exits non-zero"
assert "--spent-so-far" in o, f"spec 1: a line names --spent-so-far\n{o[-500:]}"
assert not ev, "spec 1: no .eval file when --spent-so-far is missing"

for run, spent in (("replay", "58.5"), ("loop", "58.9")):
    p, o, ev = cli(run, "--spent-so-far", spent, "--cap", "59")
    assert p.returncode != 0, f"spec 1: {run} at {spent} must refuse with non-zero exit\n{o[-500:]}"
    assert any(l.startswith("STOP") for l in o.splitlines()), f"spec 1: {run} prints a STOP line\n{o[-500:]}"
    assert not ev, f"spec 1: {run} refusal leaves no .eval file"

p, o, ev = cli("replay", "--spent-so-far", "58.5")
assert p.returncode != 0 and "STOP" in o and not ev, f"spec 1: default cap 59.0 refuses replay at 58.5\n{o[-500:]}"

print("test_launch_design: all checks passed")
