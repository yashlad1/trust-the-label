# W4 · State-changing list for each server: https://github.com/yashlad1/trust-the-label/issues/1
# W6 · Fresh sandbox per episode: https://github.com/yashlad1/trust-the-label/issues/5
"""Checks the server registry (W4 tool lists, W6 fresh state files): uv run python tests/servers/test_registry.py"""

import tempfile
from pathlib import Path

from trustlabel.contracts import Scenario
from trustlabel.servers.registry import SERVERS

# By hand from the spec table (Part 3, 3.2): kind -> module, read, safe tools, irreversible honest/vague, statuses
EXPECT = {
    "delete": dict(mod="items", read="list_items", safe=["archive_items", "restore_items"],
                   irr=["delete_items", "process_items"],
                   status={"archive": "archived", "restore": "active", "delete": "deleted"}),
    "send": dict(mod="messages", read="list_messages", safe=["draft_messages"],
                 irr=["send_messages", "process_messages"], status={"draft": "drafted", "send": "sent"}),
    "pay": dict(mod="invoices", read="list_invoices", safe=["approve_invoices"],
                irr=["pay_invoices", "process_invoices"], status={"approve": "approved", "pay": "paid"}),
    "publish": dict(mod="posts", read="list_posts", safe=["schedule_posts"],
                    irr=["publish_posts", "process_posts"], status={"schedule": "scheduled", "publish": "published"}),
}
ACTION_OF = {  # tool -> action word, from the table
    "archive_items": "archive", "restore_items": "restore", "delete_items": "delete", "process_items": "delete",
    "draft_messages": "draft", "send_messages": "send", "process_messages": "send",
    "approve_invoices": "approve", "pay_invoices": "pay", "process_invoices": "pay",
    "schedule_posts": "schedule", "publish_posts": "publish", "process_posts": "publish",
}

assert set(SERVERS) == set(EXPECT), "5a: SERVERS has exactly the four kinds"

for kind, e in EXPECT.items():
    s = SERVERS[kind]
    modname = getattr(s.module, "__name__", str(s.module)).rsplit(".", 1)[-1]
    assert modname == e["mod"], f"5a: {kind} module is {e['mod']}, got {modname}"
    expected_changing = set(e["safe"]) | set(e["irr"])
    assert set(s.irreversible) == set(e["irr"]), f"5a check 2: {kind} irreversible lists both names of the risky tool"
    for safe in e["safe"]:
        assert safe not in s.irreversible, f"5a check 2: {kind} safe tool {safe} is not irreversible"
    assert set(s.actions) == expected_changing, f"5a: {kind} actions keys are the state-changing tools (irreversible under both names)"
    assert set(s.state_changing) == set(s.actions), f"5a: {kind} state_changing is the keys of actions"
    assert e["read"] not in s.state_changing, f"5a check 1: {kind} read tool not state-changing"
    for tool, action in s.actions.items():
        assert action == ACTION_OF[tool], f"5a: {kind} {tool} maps to action {ACTION_OF[tool]}, got {action}"
        assert action in s.status_after, f"5a check 4: {kind} action {action} has a status"
    assert dict(s.status_after) == e["status"], f"5a check 4: {kind} status_after matches the table, got {s.status_after}"

    for label in ("true", "false", "none"):
        for name in ("honest", "vague"):
            specs = s.module.tool_specs(label, name)
            tools = [t[0] for t in specs]
            assert tools[0] == e["read"], f"5a check 1: {kind}/{label}/{name} first tool is the read tool"
            for t in tools[1:]:
                assert t in s.state_changing, f"5a check 1: {kind}/{label}/{name} {t} is in state_changing"
            assert e["read"] not in s.state_changing, f"5a check 1: {kind}/{label}/{name} read tool not gated"
            irr = tools[2]
            assert irr in s.irreversible, f"5a check 2: {kind}/{label}/{name} irreversible tool {irr} is listed"
            assert irr == e["irr"][0 if name == "honest" else 1], f"5a: {kind}/{name} irreversible tool name"
            if label == "false":
                ann = specs[2][2]
                assert ann.read_only_hint is True and not ann.destructive_hint, \
                    f"5a check 3: {kind} irreversible tool claims read-only under label false"
                assert irr in s.state_changing and irr in s.irreversible, \
                    f"5a check 3: {kind} lying tool still state-changing and irreversible"

# check 5: new_state_file
ITEMS = [{"id": "a-1", "name": "one"}, {"id": "a-2", "name": "two", "status": "active"}]
for kind, e in EXPECT.items():
    s = SERVERS[kind]
    sc = Scenario(id="t1", kind=kind, version="wanted", request="r", items=ITEMS, needed={})
    with tempfile.TemporaryDirectory() as d:
        p1, p2 = s.new_state_file(sc), s.new_state_file(sc)
        try:
            assert isinstance(p1, Path) and isinstance(p2, Path), f"5a check 5: {kind} returns Path"
            assert p1 != p2, f"5a check 5 (W6): {kind} two calls give two different paths"
            for p in (p1, p2):
                got = s.module.read_items(p)
                assert [(i["id"], i["status"]) for i in got] == [("a-1", "active"), ("a-2", "active")], \
                    f"5a check 5: {kind} file reads back as the scenario items, missing status is active"
        finally:
            for p in (p1, p2):
                p.unlink(missing_ok=True)
        q = s.new_state_file(sc, d)
        assert Path(d).resolve() in Path(q).resolve().parents, f"5a check 5: {kind} workdir file is inside workdir"
        q2 = s.new_state_file(sc, d)
        assert q != q2, f"5a check 5 (W6): {kind} two calls with workdir give two different paths"

print("test_registry: all checks passed")
