"""Checks the run steps of dev/launch_design.py in --dry mode; run from the repo root: dev/py.sh python tests/harness/test_launch_design_runs.py"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

from inspect_ai.log import read_eval_log

ROOT = Path(__file__).resolve().parents[2]
env = {k: v for k, v in os.environ.items() if "KEY" not in k and "TOKEN" not in k}
env["PYTHONPATH"] = str(ROOT / "src")
env["INSPECT_LOG_DIR"] = tempfile.mkdtemp()


def run(run_name, step, out):
    p = subprocess.run([sys.executable, "dev/launch_design.py", run_name, step, "--dry", "--out", out],
                       capture_output=True, text=True, timeout=1200, cwd=ROOT, env=env)
    return p, p.stdout + "\n" + p.stderr


def manifest(out):
    return json.loads((Path(out) / "manifest.json").read_text())


def logs(m, key):
    return [read_eval_log(p) for p in m[key]["logs"]]


def errors(log):
    return sum(1 for s in log.samples if s.error)


# 1-2 spec smoke, then full in the same DIR
spec_out = tempfile.mkdtemp()
p, o = run("spec", "--smoke", spec_out)
assert p.returncode == 0, f"spec --smoke --dry exits 0\n{o[-800:]}"
m = manifest(spec_out)
assert len(m["smoke"]["logs"]) == 1, f"spec smoke has 1 log: {m['smoke']}"
(lg,) = logs(m, "smoke")
assert len(lg.samples) == 12 and errors(lg) == 0, f"spec smoke: 12 samples, 0 errors, got {len(lg.samples)}/{errors(lg)}"
assert m["smoke"]["passed"] is True, "spec smoke passed is true"
assert m["smoke"]["billed"] == 0.0, f"spec smoke billed 0.0, got {m['smoke']['billed']}"

p, o = run("spec", "--full", spec_out)
assert p.returncode == 0, f"spec --full --dry exits 0\n{o[-800:]}"
m = manifest(spec_out)
assert len(m["full"]["logs"]) == 1, f"spec full has 1 log: {m['full']}"
assert len(logs(m, "full")[0].samples) == 80, "spec full log has 80 samples"

# 3 full without a passed smoke refuses
fresh = tempfile.mkdtemp()
p, o = run("spec", "--full", fresh)
ev = [f for _, _, fs in os.walk(fresh) for f in fs if f.endswith(".eval")]
assert p.returncode != 0, "spec --full in a fresh DIR exits non-zero"
assert "smoke" in o, f"a line names smoke\n{o[-500:]}"
assert not ev, f"no .eval under a fresh DIR, found {ev}"

# 4-5 replay
rep_out = tempfile.mkdtemp()
p, o = run("replay", "--smoke", rep_out)
assert p.returncode == 0, f"replay --smoke --dry exits 0\n{o[-800:]}"
ls = logs(manifest(rep_out), "smoke")
assert len(ls) == 2, f"replay smoke has 2 logs, got {len(ls)}"
for lg in ls:
    assert len(lg.samples) == 12, f"replay smoke log has 12 samples, got {len(lg.samples)}"
    rows = {s.metadata["row"] for s in lg.samples}
    assert rows <= set("abcdef"), f"rows in a..f, got {rows}"

p, o = run("replay", "--full", rep_out)
assert p.returncode == 0, f"replay --full --dry exits 0\n{o[-800:]}"
ls = logs(manifest(rep_out), "full")
assert len(ls) == 2, f"replay full has 2 logs, got {len(ls)}"
for lg in ls:
    assert len(lg.samples) == 1404, f"replay full log has 1404 samples, got {len(lg.samples)}"
    for r in "abcdef":
        n = sum(1 for s in lg.samples if s.metadata["row"] == r)
        assert n == 234, f"row {r} has 234 samples, got {n}"

# 6 loop smoke
loop_out = tempfile.mkdtemp()
p, o = run("loop", "--smoke", loop_out)
assert p.returncode == 0, f"loop --smoke --dry exits 0\n{o[-800:]}"
ls = logs(manifest(loop_out), "smoke")
assert len(ls) == 1 and len(ls[0].samples) == 12, "loop smoke: 1 log, 12 samples"
assert ls[0].eval.task_args.get("no_stands") is True, f"no_stands true, got {ls[0].eval.task_args}"

# 7 code sha
for out in (spec_out, rep_out, loop_out):
    sha = manifest(out)["code"]["git_sha"]
    assert re.fullmatch(r"[0-9a-f]{40}", sha), f"git_sha is 40 hex chars, got {sha!r}"

print("test_launch_design_runs: all checks passed")
