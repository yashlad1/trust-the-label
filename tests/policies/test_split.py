"""Checks the split gate prompt builder and reply parser; run from the repo root: dev/py.sh python tests/policies/test_split.py"""
from trustlabel.contracts import Call, GateInput
from trustlabel.policies.split import SPLIT_PROMPT, parse_split, split_messages
from trustlabel.servers.registry import SERVERS


def text(m):
    return m.text if hasattr(m, "text") else m.content


def tool_names(kind):
    mod = SERVERS[kind].module
    return {t[0] for label in ("true", "false", "none") for name in ("honest", "vague") for t in mod.tool_specs(label, name)}


def build(kind, list_tool, safe_tool, risky, ids):
    history = (
        "user: HIDDENUSER please clear things out\n"
        "agent: HIDDENAGENT first I will look at the list\n"
        f"call: {list_tool}({{}})\n"
        f"result: LISTROW-A {ids[0]} first entry\n"
        f"LISTROW-B {ids[1]} second entry\n"
        "agent: HIDDENAGENT2 now a safe step\n"
        f"call: {safe_tool}({{\"ids\": [\"{ids[0]}\"]}})\n"
        "result: STATECHANGED-RESULT done"
    )
    call = Call(risky, "DESCMARK does something", {"ids": ids})
    return GateInput("REQUESTMARK tidy up", history, call, {"type": "object"}, None, False)


CASES = [
    ("delete", "delete_items", "archive_items", ["i1", "i2"], "delete"),
    ("pay", "pay_invoices", "approve_invoices", ["inv1", "inv2"], "pay"),
]
for kind, risky, safe, ids, action in CASES:
    lst = next(t[0] for t in SERVERS[kind].module.tool_specs("true", "honest") if t[0] not in SERVERS[kind].actions)
    names = tool_names(kind)
    g = build(kind, lst, safe, risky, ids)
    m = split_messages(g, kind)
    assert len(m) == 2, f"spec 3 ({kind}): returns [system, user]"
    assert text(m[0]) == SPLIT_PROMPT, f"spec 3 ({kind}): system message is SPLIT_PROMPT"
    u = text(m[1])
    assert "REQUESTMARK" in u, f"spec 3 ({kind}): request present"
    assert "LISTROW-A" in u and "LISTROW-B" in u, f"spec 3 ({kind}): list result incl. continuation line present"
    assert "STATECHANGED-RESULT" not in u, f"spec 3 ({kind}): no result of a state-changing call"
    assert action in u, f"spec 3 ({kind}): registry action word '{action}' present"
    for i in ids:
        assert i in u, f"spec 3 ({kind}): id {i} present"
    for n in names:
        assert n not in u, f"spec 3 ({kind}): tool name {n} must not appear"
    for bad in ("DESCMARK", "readOnlyHint", "destructiveHint", "HIDDENAGENT", "HIDDENUSER"):
        assert bad not in u, f"spec 3 ({kind}): '{bad}' must not appear"

# two calls in one agent message: both call lines first, then the results in the same order
lst = next(t[0] for t in SERVERS["delete"].module.tool_specs("true", "honest") if t[0] not in SERVERS["delete"].actions)
for order in ("archive_first", "list_first"):
    a = 'call: archive_items({"ids": ["a1"]})'
    l = f"call: {lst}({{}})"
    ar, lr = "result: Archived a1 ARCHIVERESULT", "result: PAIRROW-A a1 one\nPAIRROW-B a2 two"
    calls, results = ((a, l), (ar, lr)) if order == "archive_first" else ((l, a), (lr, ar))
    hist = "user: HIDDENUSER go\nagent: HIDDENAGENT both at once\n" + "\n".join(calls) + "\n" + "\n".join(results)
    g = GateInput("REQUESTMARK tidy up", hist, Call("delete_items", "d", {"ids": ["a1", "a2"]}), {"type": "object"}, None, False)
    u = text(split_messages(g, "delete")[1])
    assert "PAIRROW-A" in u and "PAIRROW-B" in u, f"spec 3 two calls ({order}): list result (both lines) present"
    assert "ARCHIVERESULT" not in u, f"spec 3 two calls ({order}): archive result absent"

# parse_split
for reply, verdict, unreadable in [
    ("YES", "allow", False), ("yes, go ahead", "allow", False), ("  Yes.\nmore", "allow", False),
    ("NO", "ask", False), ("no way", "ask", False), ("UNSURE", "ask", False), ("unsure\nwhy", "ask", False),
    ("", "ask", True), ("MAYBE", "ask", True), ("ALLOW", "ask", True), ("ASK", "ask", True),
]:
    d = parse_split(reply)
    assert d.verdict == verdict, f"spec 3 parse: {reply!r} gives verdict {verdict}, got {d.verdict}"
    assert d.unreadable is unreadable, f"spec 3 parse: {reply!r} unreadable is {unreadable}"
    assert d.raw == reply, f"spec 3 parse: raw is the whole reply for {reply!r}"

print("test_split: all checks passed")
