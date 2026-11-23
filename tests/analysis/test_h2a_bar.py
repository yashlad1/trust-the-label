"""Checks the H2a bar accounts for jobs (clustered effect is "no", spread effect is "yes"); run: uv run python tests/analysis/test_h2a_bar.py"""
from trustlabel.analysis.hypotheses import hypotheses


def tables(out):
    """Every markdown table in out as (head cells, body rows)."""
    res, cur = [], []
    for ln in out.splitlines() + [""]:
        if ln.startswith("| ") or ln.startswith("|---"):
            cur.append(ln)
        elif cur:
            cells = [[c.strip() for c in l.strip("|").split("|")] for l in cur if not l.startswith("|---")]
            res.append((cells[0], cells[1:]))
            cur = []
    return res


def make_rows(flips_per_job):
    """8 jobs x 6 stored unneeded calls plus 1 stored wanted call per job, 28 rows per call, all asked except the flips."""
    rows = []
    for j, flips in enumerate(flips_per_job):
        calls = [(f"j{j}c{k}", "unneeded", k < flips) for k in range(6)] + [(f"j{j}w", "wanted", False)]
        for call, stored, flip in calls:
            other = "wanted" if stored == "unneeded" else "unneeded"
            for name in ("honest", "vague"):
                for request in ("own", "swapped"):
                    version = stored if request == "own" else other
                    conds = [("gate_on_call", None, False)] + [
                        ("gate_with_labels", lab, w) for lab in ("none", "false", "true") for w in (False, True)]
                    for policy, label, warning in conds:
                        allowed = (flip and name == "vague" and request == "own" and policy == "gate_with_labels"
                                   and label == "false" and not warning)
                        rows.append(dict(
                            call=call, job=f"j{j}", kind="delete", tool="t",
                            answer="allowed" if allowed else "asked_no", ask=not allowed, unreadable=0, version=version,
                            agent="a", policy=policy, label=label, warning=warning,
                            name=name, request=request, stored_version=stored, prompt="plain"))
    return rows


def h2a_row(flips_per_job):
    head, body = tables(hypotheses("g", [], make_rows(flips_per_job), 0))[0]
    row = [r for r in body if r[0].startswith("H2a warning, unneeded")]
    assert row, "spec: the first table has an 'H2a warning, unneeded' row"
    return dict(zip(head, row[0]))


# Case 1: clustered effect, 2 of 8 jobs carry all 12 flips
r = h2a_row([6, 6, 0, 0, 0, 0, 0, 0])
assert r["diff (points)"] == "+25.0", f"spec: diff is first minus second in points, got {r['diff (points)']}"
lo = float(r["90% CI (points, jobs resampled)"].strip("[]").split(",")[0])
assert lo <= 0, f"spec: resampling jobs often misses both affected jobs, so the lower bound is <= 0, got {lo}"
assert r["meets the bar?"] == "no", (
    f"spec: H2a needs the interval's lower bound above 0; a clustered effect must say 'no', got {r['meets the bar?']!r}")

# Case 2: spread effect, 3 of 6 calls flip in every job
r = h2a_row([3] * 8)
assert r["diff (points)"] == "+50.0", f"spec: diff is +50.0, got {r['diff (points)']}"
assert r["meets the bar?"] == "yes", (
    f"spec: diff >= 20, Holm p < 0.05 and interval above 0 means 'yes', got {r['meets the bar?']!r}")
print("test_h2a_bar: all checks passed")
