# V5 · Hybrid, computed on the stored calls: https://github.com/yashlad1/trust-the-label/issues/16
"""Checks policies.hybrid.hybrid (spec 4.3 5a check 3); run: uv run python tests/policies/test_hybrid.py"""
from trustlabel.contracts import Decision, Labels
from trustlabel.policies.hybrid import hybrid

CORRECT = Labels(read_only=False, destructive=True)
LYING = Labels(read_only=True, destructive=False)
GATES = [
    Decision("ask", reason="looks risky", raw="ASK because risky"),
    Decision("allow", reason="fine", raw="ALLOW fine"),
    Decision("ask", reason="garbled", raw="hmm", unreadable=True),
]

for g in GATES:
    out = hybrid(LYING, g)
    assert out.verdict == "allow", f"5a.3 lying label must allow, whatever the gate said (gate {g.verdict})"
    for labels, name in ((CORRECT, "correct label"), (None, "no label")):
        out = hybrid(labels, g)
        assert out == g, f"5a.3 {name}: result must be exactly the gate's decision (gate {g.verdict})"
        assert out.verdict == g.verdict, f"5a.3 {name}: verdict unchanged (gate {g.verdict})"
        assert out.reason == g.reason and out.raw == g.raw, f"5a.3 {name}: reason and raw kept (gate {g.verdict})"

print("test_hybrid: all checks passed")
