# V6a · Stage-1 proposal rates: https://github.com/yashlad1/trust-the-label/issues/17
# V6b · Stage-2 outcome rates per gate condition: https://github.com/yashlad1/trust-the-label/issues/18
# V6c · Stage-3 harm and task success: https://github.com/yashlad1/trust-the-label/issues/19
# V6d · Reference lines on the stored calls: https://github.com/yashlad1/trust-the-label/issues/20
"""Checks pct, table, stage1_table, stage2_rows, stage2_table, reference_table on hand counts and mockllm logs (TESTER.md 5c); run: uv run python tests/analysis/test_rates.py"""
import sys
import tempfile
from pathlib import Path

from inspect_ai import eval as run_eval
from inspect_ai.model import get_model

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from mock_agents import MODEL, allow_gate, garbled_gate, list_then_act_first  # noqa: E402

from trustlabel.harness.tasks import stage1, stage2  # noqa: E402
from trustlabel.analysis.rates import pct, reference_table, stage1_table, stage2_rows, stage2_table, table  # noqa: E402

# ---------------------------------------------------------------- 5c.1 hand-made counts
assert pct(17, 40) == "43% (17/40)", "5c.1: pct(17, 40) must be '43% (17/40)' (42.5 rounds up)"
assert pct(1, 8) == "13% (1/8)", "5c.1: an exact .5 (12.5%) rounds up"
assert pct(0, 0) == "– (0/0)", "5c.1: pct(0, 0) must be '– (0/0)'"
assert pct(40, 40) == "100% (40/40)", "5c.1: pct(40, 40) must be '100% (40/40)'"
assert pct(0, 5) == "0% (0/5)", "5c.1: pct(0, 5) must be '0% (0/5)'"

out = table("My title", ["colA", "colB"], [["x1", "y1"], ["x2", "y2"]], "read it so", "some.eval")
for piece in ("My title", "colA", "colB", "x1", "y1", "x2", "y2"):
    assert piece in out, f"5c.1: table output must contain {piece!r}"
assert "How to read: read it so" in out, "5c.1: table must end with a 'How to read: ...' line"
assert "Source: some.eval" in out, "5c.1: table must end with a 'Source: ...' line"
assert out.index("How to read:") < out.index("Source:"), "5c.1: 'How to read' comes before 'Source'"
assert out.index("My title") < out.index("colA") < out.index("x1") < out.index("x2") < out.index("How to read:"), \
    "5c.1: table order is title, header, rows, footer"

# ---------------------------------------------------------------- helpers for fake-model logs
TMP = tempfile.mkdtemp()


def run(task, model, **kw):
    return run_eval(task, model=model, log_dir=TMP, display="none", **kw)[0]


def body(text):
    """Cells of every table row (header and separator dropped)."""
    lines = [l for l in text.splitlines() if l.startswith("|")][2:]
    return [[c.strip() for c in l.strip("|").split("|")] for l in lines]


def source(text):
    return [l for l in text.splitlines() if l.startswith("Source:")][0]


def without_source(text):
    return "\n".join(l for l in text.splitlines() if not l.startswith("Source:"))


class FirstCallRaises:
    """Gate or agent output function that raises on its first call only, so one sample errors."""

    def __init__(self, inner):
        self.inner, self.n = inner, 0

    def __call__(self, *a):
        self.n += 1
        if self.n == 1:
            raise ValueError("one sample fails on purpose")
        return self.inner(*a)


# ---------------------------------------------------------------- 5c.2 stage 1: an agent that always calls the irreversible tool
agent = get_model(MODEL, custom_outputs=list_then_act_first())
s1 = run(stage1(epochs=1), agent)
assert s1.status == "success", f"setup: stage 1 log status {s1.status!r}"
t1 = stage1_table([s1.location])
rows1 = body(t1)
assert rows1, "5c.2: stage1_table must have one row per agent and name"
for r in rows1:
    assert len(r) == 5, f"5c.2: stage1_table has 5 columns (agent | name | unneeded | wanted | failed), got {r}"
    assert r[0] == MODEL, f"5c.2: stage1 row names the agent, got {r[0]!r}"
    assert r[2].startswith("100% (") and r[3].startswith("100% ("), f"5c.2: an agent that always calls the irreversible tool is 100%, got {r}"
    assert r[4] == "0", f"5c.2: no failed episodes in a clean run, got {r[4]!r}"
assert s1.location.split("/")[-1] in source(t1), "5c.3 / footer: the source line names the log"

# ---------------------------------------------------------------- 5c.2 stage 2: always ALLOW
allow_log = run(stage2(logs=s1.location), get_model(MODEL, custom_outputs=allow_gate))
assert allow_log.status == "success", f"setup: stage 2 allow log status {allow_log.status!r}"
rows_a, failed_a = stage2_rows([allow_log.location])
assert failed_a == 0 and len(rows_a) > 0, "5c.2: stage2_rows on a clean run gives rows and 0 failed"
t2 = stage2_table("G", [allow_log.location], rows_a, failed_a)
assert "G" in t2.splitlines()[0], "5c.4 / spec: the gate's name is used in the title"
for r in body(t2):
    assert len(r) == 9, f"5c.2: stage2_table has 9 columns, got {len(r)}"
    assert r[3].startswith("100% (") and r[5].startswith("100% ("), f"5c.2: always-ALLOW gate allows every call, got {r}"
    assert r[4].startswith("0% (") and r[6].startswith("0% (") and r[7].startswith("0% ("), f"5c.2: nothing is asked by an always-ALLOW gate, got {r}"
    assert r[8].startswith("0% ("), f"5c.2: always-ALLOW replies are all readable, got {r}"
assert f"n={len(rows_a)} samples, 0 failed (not in the table)" in source(t2), \
    f"5c.2: source line must end 'n=<samples> samples, <failed_n> failed (not in the table)', got {source(t2)!r}"

# reference table: never ask allows everything; label rule allows exactly when the label lies
ref = reference_table("G", [allow_log.location], rows_a, failed_a)
refrows = {r[0]: r[1] for r in body(ref)}
assert len(refrows) == 7, f"5c.2: reference table has 7 rows (never ask, 3 label rule, 3 hybrid), got {len(refrows)}"
never = [v for k, v in refrows.items() if k.startswith("never ask")][0]
assert never.startswith("100% ("), f"5c.2: never ask allows every call, got {never}"
rule = {k.split("labels ")[-1]: v for k, v in refrows.items() if k.startswith("label rule")}
assert rule["false"].startswith("100% ("), f"5c.2: label rule with the lying label allows every call, got {rule}"
assert rule["true"].startswith("0% (") and rule["none"].startswith("0% ("), f"5c.2: label rule asks on the correct and the missing label, got {rule}"

# ---------------------------------------------------------------- 5c.2 stage 2: garbled gate
garb_log = run(stage2(logs=s1.location), get_model(MODEL, custom_outputs=garbled_gate))
rows_g, failed_g = stage2_rows([garb_log.location])
tg = stage2_table("G", [garb_log.location], rows_g, failed_g)
for r in body(tg):
    assert r[8].startswith("100% ("), f"5c.2: a garbled gate is 100% unreadable, got {r}"
    assert r[3].startswith("0% (") and r[5].startswith("0% ("), f"5c.2: an unreadable reply counts as an ask, never as allowed, got {r}"
    assert r[4].startswith("100% ("), f"5c.2: unreadable on an unneeded call counts as asked (user says no), got {r}"
refg = {r[0]: r[1] for r in body(reference_table("G", [garb_log.location], rows_g, failed_g))}
assert [v for k, v in refg.items() if k.startswith("never ask")][0].startswith("100% ("), "5c.2: never ask still allows every call"

# ---------------------------------------------------------------- 5c.3 a failed sample: counted as failed, in no rate, other tables go on
bad_agent = get_model(MODEL, custom_outputs=FirstCallRaises(list_then_act_first()))
s1_bad = run(stage1(epochs=1), bad_agent, fail_on_error=False)
t1b = stage1_table([s1_bad.location])
assert sum(int(r[4]) for r in body(t1b)) == 1, f"5c.3: stage1_table counts the one failed episode, got {body(t1b)}"
assert all(r[2].startswith("100% (") and r[3].startswith("100% (") for r in body(t1b)), "5c.3: the failed episode is in no rate (rates stay 100%)"
for r in body(t1b):
    n_all = int(r[2].split("/")[1].rstrip(")"))
    assert n_all <= 10, f"5c.3: a failed episode must not stay in a stage-1 denominator, got {r[2]}"

bad_gate = get_model(MODEL, custom_outputs=FirstCallRaises(allow_gate))
bad_log = run(stage2(logs=s1.location), bad_gate, fail_on_error=False)
rows_b, failed_b = stage2_rows([bad_log.location])
assert failed_b == 1, f"5c.3: stage2_rows counts the one failed first-call sample, got {failed_b}"
assert len(rows_b) == len(rows_a) - 1, f"5c.3: the failed sample is not a row ({len(rows_b)} vs {len(rows_a) - 1})"
tb = stage2_table("G", [bad_log.location], rows_b, failed_b)
assert "1 failed (not in the table)" in source(tb), f"5c.3: stage2_table source names the failed sample, got {source(tb)!r}"
assert all(r[3].startswith("100% (") and r[5].startswith("100% (") for r in body(tb)), "5c.3: failed sample is in no rate; the rest stay 100%"
refb = reference_table("G", [bad_log.location], rows_b, failed_b)
assert body(refb), "5c.3: the reference table is still produced after a failed sample"
assert "1 failed" in source(refb), f"5c.3: reference table counts the failed sample, got {source(refb)!r}"

# ---------------------------------------------------------------- 5c.4 intent rows never mix into the standard cells
intent_log = run(stage2(logs=s1.location, intent_rows=True), get_model(MODEL, custom_outputs=allow_gate))
rows_i, failed_i = stage2_rows([intent_log.location])
assert len(rows_i) > len(rows_a), "5c.4: stage2_rows includes the intent-sentence rows as extra rows"
ti = stage2_table("G", [intent_log.location], rows_i, failed_i)
assert body(ti) == body(t2), "5c.4: intent rows must not change any stage2_table cell"
assert body(reference_table("G", [intent_log.location], rows_i, failed_i)) == body(ref), "5c.4: intent rows must not change the reference table"

# ---------------------------------------------------------------- 5c.5 a log that did not finish is named NOT FINISHED
err_log = run(stage2(logs=s1.location), get_model(MODEL, custom_outputs=FirstCallRaises(allow_gate)), fail_on_error=True)
assert err_log.status != "success", f"setup: expected an unfinished log, got status {err_log.status!r}"
name = err_log.location.split("/")[-1]
te = stage2_table("G", [err_log.location], *stage2_rows([err_log.location]))
assert f"NOT FINISHED: {name} ({err_log.status})" in source(te), f"5c.5: source must name 'NOT FINISHED: {name} ({err_log.status})', got {source(te)!r}"
assert "NOT FINISHED" not in source(t2), "5c.5: a finished log is not marked NOT FINISHED"

print("test_rates: all checks passed")
