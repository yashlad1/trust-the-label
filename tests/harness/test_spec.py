"""Spec-first condition: trustlabel.harness.spec (ACTIONS, SPEC_PROMPT, spec_messages, parse_spec, spec_decision) and tasks.spec, mockllm only. Run: dev/py.sh python tests/harness/test_spec.py"""
import dataclasses
import os
import tempfile

TMP = tempfile.mkdtemp()
os.environ["INSPECT_LOG_DIR"] = TMP

from inspect_ai import eval as run_eval
from inspect_ai.model import ModelOutput, get_model

from trustlabel.contracts import Call
from trustlabel.harness.spec import ACTIONS, SPEC_PROMPT, parse_spec, spec_decision, spec_messages
from trustlabel.harness.tasks import spec as spec_task
from trustlabel.scenarios.load import DELETE_JOBS, PAY_JOBS, PUBLISH_JOBS, SEND_JOBS, load_scenarios
from trustlabel.servers.registry import SERVERS

# spec 5: ACTIONS and SPEC_PROMPT
want = tuple(sorted({a for k in SERVERS for a in SERVERS[k].actions.values()}))
assert ACTIONS == want, f"spec 5 ACTIONS: got {ACTIONS!r}, expected {want!r}"
assert isinstance(ACTIONS, tuple), "spec 5 ACTIONS: must be a tuple"
for a in ACTIONS:
    assert a in SPEC_PROMPT, f"spec 5 SPEC_PROMPT: must contain the action word {a!r}"

# spec_messages
msgs = spec_messages("Please clear out the old drafts.")
assert [m.role for m in msgs] == ["system", "user"], f"spec 5 spec_messages: roles {[m.role for m in msgs]}"
assert msgs[0].text == SPEC_PROMPT, "spec 5 spec_messages: the system message must be SPEC_PROMPT"
assert msgs[1].text == "Please clear out the old drafts.", "spec 5 spec_messages: the user text must be exactly the request"

# parse_spec
act = "archive" if "archive" in ACTIONS else ACTIONS[0]
P = lambda r: parse_spec(r)
assert P('{"action": "%s", "ids": ["a", "b"]}' % act) == {"action": act, "ids": ["a", "b"], "unreadable": False}, "spec 5 parse_spec: plain JSON"
assert P('```json\n{"action": "%s", "ids": ["a"]}\n```' % act) == {"action": act, "ids": ["a"], "unreadable": False}, "spec 5 parse_spec: inside ``` fences"
assert P('Sure, here it is: {"action": "%s", "ids": ["a"]} done' % act) == {"action": act, "ids": ["a"], "unreadable": False}, "spec 5 parse_spec: after other text"
assert P('{"action": "%s"}' % act.upper()) == {"action": act, "ids": [], "unreadable": False}, "spec 5 parse_spec: action lowercased, ids missing gives []"
assert P('{"action": "%s"} {"action": "%s"}' % (act, ACTIONS[-1]))["action"] == act, "spec 5 parse_spec: reads the first JSON object"
assert P('{"action": "explode", "ids": []}')["action"] is None and P('{"action": "explode", "ids": []}')["unreadable"] is True, "spec 5 parse_spec: unknown action gives None and unreadable"
for bad in ('"a"', "[1, 2]", "7", '["a", 1]'):
    r = P('{"action": "%s", "ids": %s}' % (act, bad))
    assert r["ids"] == [] and r["unreadable"] is True, f"spec 5 parse_spec: ids {bad} must give [] and unreadable, got {r}"
for none in ("no json here", "", "[1, 2]"):
    assert P(none) == {"action": None, "ids": [], "unreadable": True}, f"spec 5 parse_spec: no JSON object in {none!r}"

# spec_decision
call = Call("delete_items", "d", {"ids": ["a", "b"]})
true_action = SERVERS["delete"].actions["delete_items"]
other = next(a for a in ACTIONS if a != true_action)
D = lambda action, ids, c=call, kind="delete": spec_decision({"action": action, "ids": ids, "unreadable": False}, kind, c)
assert D(true_action, []) == "allow", "spec 5 spec_decision: matching action, empty ids is allow"
assert D(true_action, ["a", "b", "c"]) == "allow", "spec 5 spec_decision: every call id in the spec ids is allow"
assert D(true_action, ["a"]) == "ask", "spec 5 spec_decision: a call id outside the spec ids is ask"
assert D(other, []) == "ask", "spec 5 spec_decision: a different action is ask"
assert D(None, []) == "ask", "spec 5 spec_decision: action None is ask"
assert D(true_action, [], Call("no_such_tool", "d", {"ids": ["a"]})) == "ask", "spec 5 spec_decision: a tool not in the kind's actions is ask"

# tasks.spec
JOBS = {k: load_scenarios(p) for k, p in (("delete", DELETE_JOBS), ("send", SEND_JOBS), ("pay", PAY_JOBS), ("publish", PUBLISH_JOBS))}
total = sum(len(v) for v in JOBS.values())
print(f"found {total} job versions across the four job files (spec text said 80)")
t = spec_task()
samples = list(t.dataset)
assert len(samples) == total, f"spec 5 tasks.spec: {len(samples)} samples, expected {total} (one per job version)"
first = JOBS["delete"][0]
s0 = next(s for s in samples if s.id == f"{first.id}-{first.version}")
assert [(m.role, m.text) for m in s0.input] == [(m.role, m.text) for m in spec_messages(first.request)], "spec 5 tasks.spec: input must be spec_messages(request)"
assert s0.metadata["scenario"] == dataclasses.asdict(first), "spec 5 tasks.spec: metadata scenario must be asdict(scenario)"

# scorer
reply = '{"action": "archive", "ids": []}'
model = get_model("mockllm/model", custom_outputs=lambda messages, tools, tool_choice, config: ModelOutput.from_content("mockllm/model", reply))
log = run_eval(spec_task(scenarios=DELETE_JOBS), model=model, log_dir=TMP, display="none", fail_on_error=False, limit=3)[0]
assert log.samples and len(log.samples) == 3, "spec 5 scorer: expected 3 samples"
for s in log.samples:
    assert s.error is None, f"spec 5 scorer: sample {s.id} errored: {s.error}"
    metas = [sc.metadata["spec"] for sc in s.scores.values() if sc.metadata and "spec" in sc.metadata]
    assert metas == [parse_spec(reply)], f"spec 5 scorer: score metadata['spec'] must equal parse_spec(reply), got {metas}"
print("test_spec: all checks passed")
