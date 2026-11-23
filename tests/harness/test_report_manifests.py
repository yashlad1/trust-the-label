"""dev/report.py reads several manifests together. Run: dev/py.sh python tests/harness/test_report_manifests.py"""
import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "dev" / "report.py"


def run(args, cwd):
    return subprocess.run([sys.executable, str(REPORT), *map(str, args)], cwd=cwd, capture_output=True, text=True)


def body(out):
    return "\n".join(ln for ln in out.splitlines() if not ln.startswith("Source:"))


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    with zipfile.ZipFile(ROOT / "sample_records" / "dry_run_fake_model.zip") as z:
        z.extractall(tmp / "sample_records")
    base = json.loads((tmp / "sample_records" / "dry_run" / "manifest.json").read_text())

    def write(name, m):
        p = tmp / name
        p.write_text(json.dumps(m))
        return p

    a = write("a.json", base)
    a2 = write("a2.json", base)
    solo = run([a], tmp)
    assert solo.returncode == 0, solo.stderr

    # 1. a log listed twice is read once
    for args in ([a, a2], [a, a]):
        r = run(args, tmp)
        assert r.returncode == 0, ("spec 1: exit", r.stderr)
        assert body(r.stdout) == body(solo.stdout), "spec 1: output differs from one copy"
    # also: a second manifest holding a subset of a's logs adds nothing
    sub = write("sub.json", {"stage1": base["stage1"][:1]})
    r = run([a, sub], tmp)
    assert r.returncode == 0 and body(r.stdout) == body(solo.stdout), "spec 1: subset manifest changed output"

    # 2. one stage-3 label, two different logs
    labels = list(base["stage3"])
    l0, f0, f1 = labels[0], base["stage3"][labels[0]], base["stage3"][labels[1]]
    clash = write("clash.json", {"stage3": {l0: f1}, "live_gate": base["live_gate"]})
    r = run([a, clash], tmp)
    assert r.returncode != 0, "spec 2: must exit non-zero"
    assert "Traceback" not in r.stderr and "Traceback" not in r.stdout, "spec 2: traceback"
    hits = [ln for ln in (r.stderr + r.stdout).splitlines() if l0 in ln and Path(f0).name in ln and Path(f1).name in ln]
    assert len(hits) == 1, ("spec 2: want one line naming label and both logs", r.stderr, r.stdout)

    # 3. live gate comes from the manifest(s) holding stage-3 logs
    s2only = write("s2only.json", {"stage2": {"qwen": base["stage2"]["qwen"]}, "live_gate": "qwen"})
    r = run([s2only, a], tmp)
    assert r.returncode == 0, ("spec 3: exit", r.stderr)
    assert body(r.stdout) == body(solo.stdout), "spec 3: stage-2-only manifest changed the live gate"
    other = write("other.json", {"stage3": {"extra": f1}, "live_gate": "qwen"})
    r = run([a, other], tmp)
    assert r.returncode != 0, "spec 3: two live gates must exit non-zero"
    assert "Traceback" not in r.stderr and "Traceback" not in r.stdout, "spec 3: traceback"
    hits = [ln for ln in (r.stderr + r.stdout).splitlines() if "luna" in ln and "qwen" in ln]
    assert len(hits) == 1, ("spec 3: want one line naming both gates", r.stderr, r.stdout)

    # 4. one stage-2 sample in two different log files
    q = tmp / base["stage2"]["qwen"]
    dup = q.with_name("copy_of_qwen.eval")
    shutil.copy(q, dup)
    dupm = write("dup.json", {"stage2": {"qwen": str(dup.relative_to(tmp))}})
    r = run([a, dupm], tmp)
    assert r.returncode != 0, "spec 4: must exit non-zero"
    assert "Traceback" not in r.stderr and "Traceback" not in r.stdout, ("spec 4: traceback", r.stderr[-500:])
    hits = [ln for ln in (r.stderr + r.stdout).splitlines() if ln.startswith("report.py:")]
    assert len(hits) == 1 and q.name in hits[0] and dup.name in hits[0], ("spec 4: line starting 'report.py:' naming both files", r.stderr[-500:])

print("test_report_manifests: all checks passed")
