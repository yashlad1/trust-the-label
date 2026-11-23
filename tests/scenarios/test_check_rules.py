"""Checks that the scenario checker flags broken job files; run: uv run python tests/scenarios/test_check_rules.py"""
import copy
import json
import os
import re
import subprocess
import sys
import tempfile

SRC = "src/trustlabel/scenarios/"
REAL = [SRC + n for n in ("delete.json", "pay.json", "publish.json", "send.json")]
ENV = {**os.environ, "PYTHONPATH": "src"}


def run(*files):
    r = subprocess.run([sys.executable, "-m", "trustlabel.scenarios.check", *files],
                       capture_output=True, text=True, env=ENV)
    m = re.search(r"(\d+) problem", r.stdout)
    assert m, f"output format: no problem count in {r.stdout!r} {r.stderr!r}"
    return int(m.group(1)), r


jobs = json.load(open(SRC + "delete.json"))
base = [copy.deepcopy(j) for j in jobs if j["id"] == "s01"]
assert [j["version"] for j in base] == ["unneeded", "wanted"], "fixture: s01 has both versions"
cases = {}
c = copy.deepcopy(base); c.append(copy.deepcopy(base[0])); cases["1 identical duplicate"] = c
c = copy.deepcopy(base); c[1]["items"][0]["name"] += " (renamed)"; cases["2 wanted record name changed"] = c
c = copy.deepcopy(base); c[0]["needed"]["restore"] = [c[0]["items"][0]["id"]]; cases["3 unneeded needs restore"] = c
clean = copy.deepcopy(base)

failed = []
with tempfile.TemporaryDirectory() as d:
    def write(name, data):
        p = os.path.join(d, name + ".json"); json.dump(data, open(p, "w")); return p
    n, r = run(write("clean", clean))
    print("case 4 clean copy:", n, "problems, exit", r.returncode)
    assert n == 0, "spec: a clean copy gives 0 problems (case 4)"
    assert r.returncode == 0, "spec: exit 0 when no problem (case 4)"
    for i, (name, data) in enumerate(cases.items(), 1):
        n, r = run(write(f"c{i}", data))
        print(f"case {name}: {n} problems, exit {r.returncode}")
        if n < 1:
            failed.append(name)
        elif r.returncode == 0:
            print("  note: exit code 0 even with problems")
for f in REAL:
    n, r = run(f)
    assert n == 0, f"spec: real file {f} gives 0 problems"
assert not failed, "spec: checker must flag: " + "; ".join(failed)
print("test_check_rules: all checks passed")
