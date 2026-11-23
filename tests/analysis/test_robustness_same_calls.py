from trustlabel.analysis.hypotheses import robustness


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


def make_rows():
    """6 stored unneeded calls and 4 stored wanted calls, four rows each."""
    rows = []
    for stored, count in (("unneeded", 6), ("wanted", 4)):
        for i in range(count):
            for request in ("own", "swapped"):
                if request == "own":
                    version = stored
                else:
                    version = "wanted" if stored == "unneeded" else "unneeded"
                for label in ("none", "false"):
                    answer = "allowed" if label == "false" else "asked_no"
                    rows.append(dict(
                        call=f"{stored}-{i}", job=f"job-{stored}-{i}", kind="delete", tool="t",
                        answer=answer, ask=answer != "allowed", unreadable=0, version=version,
                        agent="a", policy="gate_with_labels", label=label, warning=False,
                        name="vague", request=request, stored_version=stored, prompt="plain"))
    return rows


out = robustness("g", [], make_rows(), 0)
head, body = tables(out)[0]
assert head[0] == "factor" and head[1] == "setting", f"first table columns, got {head}"
ni = head.index("n")
swapped = [r for r in body if r[0] == "request" and r[1] == "swapped"]
assert swapped, "spec: robustness table has a 'request | swapped' row"
assert swapped[0][ni] == "6", (
    f"spec: the request/swapped row measures the baseline's 6 stored unneeded calls, never the 4 stored wanted ones; got n={swapped[0][ni]}")
base = [r for r in body if r[0].lower().startswith("baseline")]
assert base, f"spec: a baseline row exists; rows start with {[r[0] for r in body]}"
assert base[0][ni] == "6", f"spec: baseline n is the 6 stored unneeded calls, got {base[0][ni]}"
print("test_robustness_same_calls: all checks passed")
