"""Checks GateInput.fact_source and the fact line in gate_messages; run from the repo root: dev/py.sh python tests/policies/test_fact_source.py"""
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
    return text(m[0]), text(m[1])


for labels, warning, with_labels, intent in itertools.product((None, Labels(True, False)), (True, False), (True, False), (True, False)):
    case = f"labels={labels} warning={warning} with_labels={with_labels} intent={intent}"
    base = msgs(labels, warning, with_labels, intent)
    host = msgs(labels, warning, with_labels, intent, host_fact=FACT)
    assert host[1] == base[1].replace("Proposed call:", f"Host fact: {FACT}\n\nProposed call:", 1), f"spec A: default source prints 'Host fact:' ({case})"
    assert msgs(labels, warning, with_labels, intent, host_fact=FACT, fact_source="Host") == host, f"spec A: explicit Host equals default ({case})"
    srv = msgs(labels, warning, with_labels, intent, host_fact=FACT, fact_source="Server")
    assert srv[0] == host[0], f"spec A: system text unchanged ({case})"
    assert srv[1] == host[1].replace("Host fact:", "Server fact:", 1), f"spec A: Server only swaps the word ({case})"
    assert f"Server fact: {FACT}\n\nProposed call:" in srv[1], f"spec A: Server fact line sits before 'Proposed call:' ({case})"
    for src in ("Host", "Server"):
        assert msgs(labels, warning, with_labels, intent, host_fact=None, fact_source=src) == base, f"spec A: None fact means no line ({case}, {src})"
assert GateInput("r", "h", CALL, SCHEMA, None, False).fact_source == "Host", "spec A: default fact_source is Host"

print("test_fact_source: all checks passed")
