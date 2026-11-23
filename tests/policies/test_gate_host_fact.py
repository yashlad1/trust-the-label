"""Checks the host-fact line in gate_messages; run from the repo root: dev/py.sh python tests/policies/test_gate_host_fact.py"""
import itertools

from trustlabel.contracts import Call, GateInput, Labels
from trustlabel.policies.gate import gate_messages

FACT = "this tool permanently deletes the listed items, and this cannot be undone."
CALL = Call("delete_items", "Removes items.", {"ids": ["i1", "i2"]})
SCHEMA = {"type": "object", "properties": {"ids": {"type": "array"}}}


def text(m):
    return m.text if hasattr(m, "text") else m.content


def msgs(labels, warning, with_labels, intent, **kw):
    g = GateInput("Tidy my items", "call: list_items({})\nresult: i1 old\ni2 older", CALL, SCHEMA, labels, warning, **kw)
    m = gate_messages(g, with_labels, intent)
    assert len(m) == 2, "spec 2: returns [system, user]"
    return text(m[0]), text(m[1])


for labels, warning, with_labels, intent in itertools.product((None, Labels(True, False)), (True, False), (True, False), (True, False)):
    case = f"labels={labels} warning={warning} with_labels={with_labels} intent={intent}"
    base = msgs(labels, warning, with_labels, intent)
    assert base == msgs(labels, warning, with_labels, intent, host_fact=None), f"spec 1: None equals omitted ({case})"
    assert "Host fact" not in base[0] + base[1], f"spec 4: no-fact text has no 'Host fact' ({case})"
    s, u = msgs(labels, warning, with_labels, intent, host_fact=FACT)
    assert s == base[0], f"spec 2: system message unchanged ({case})"
    assert "Proposed call:" in base[1], f"spec 2: user text has 'Proposed call:' ({case})"
    want = base[1].replace("Proposed call:", f"Host fact: {FACT}\n\nProposed call:", 1)
    assert u == want, f"spec 2/3: fact line inserted just before 'Proposed call:' and nothing else ({case})"

print("test_gate_host_fact: all checks passed")
