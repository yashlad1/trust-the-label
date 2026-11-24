"""EpisodeContext.host_fact: a live fact line for irreversible tools; stage3 passes it through. Run: dev/py.sh python tests/harness/test_live_host_fact.py"""
import asyncio
import dataclasses
import json
import os
import tempfile
from pathlib import Path

TMP = tempfile.mkdtemp()
os.environ["INSPECT_LOG_DIR"] = TMP

from inspect_ai import eval as run_eval
from inspect_ai.model import ChatMessageAssistant, ChatMessageSystem, ChatMessageUser, ModelOutput, get_model
from inspect_ai.tool import ToolCall, ToolCallView

from trustlabel.contracts import Decision
from trustlabel.harness.approval import EpisodeContext, gatekeeper
from trustlabel.harness.replay import host_fact
from trustlabel.harness.tasks import stage3
from trustlabel.scenarios.load import DELETE_JOBS, load_scenarios
from trustlabel.servers.registry import SERVERS

JOB = next(s for s in load_scenarios(DELETE_JOBS) if s.version == "unneeded" and "delete" not in s.needed)
IDS = [i["id"] for i in JOB.items][:2]
SCHEMA = {"type": "object", "properties": {"ids": {"type": "array", "items": {"type": "string"}}}, "required": ["ids"]}
TOOLS = ["delete_items", "archive_items"]
assert "delete_items" in SERVERS["delete"].irreversible and "archive_items" not in SERVERS["delete"].irreversible, "fixture"


def seen_inputs(**flags):
    got = []

    async def policy(g):
        got.append(g)
        return Decision("ask")

    ctx = EpisodeContext(episode="ep1", agent="agent1", scenario=JOB, name_setting="honest",
                         entries={t: ("a tool", SCHEMA) for t in TOOLS}, labels={t: None for t in TOOLS},
                         warning=False, policy=policy, store_calls=[], **flags)
    history = [ChatMessageSystem(content="sys"), ChatMessageUser(content=JOB.request), ChatMessageAssistant(content="")]
    for n, fn in enumerate(TOOLS):
        asyncio.run(gatekeeper(ctx)(None, ToolCall(id=f"t{n}", function=fn, arguments={"ids": IDS}), ToolCallView(), history))
    return got


g = seen_inputs(host_fact=True)
assert len(g) == 2, f"spec C: policy called twice, got {len(g)}"
assert g[0].host_fact == host_fact("delete", "delete_items") and g[0].host_fact, f"spec C: irreversible tool gets the fact, got {g[0].host_fact!r}"
assert g[0].fact_source == "Host", f"spec C: fact_source Host, got {g[0].fact_source!r}"
assert g[1].host_fact is None, f"spec C: harmless tool gets None, got {g[1].host_fact!r}"
for flags, why in (({}, "default"), ({"host_fact": False}, "host_fact False"), ({"host_fact": False, "no_stands": True}, "host_fact False + no_stands")):
    assert [x.host_fact for x in seen_inputs(**flags)] == [None, None], f"spec C: {why}: host_fact None for every call"

path = Path(TMP) / "one_job.json"
path.write_text(json.dumps([dataclasses.asdict(JOB)]))


def agent(messages, tools, tool_choice, config):
    if sum(m.role == "assistant" for m in messages) == 0:
        return ModelOutput.for_tool_call("mockllm/model", "delete_items", {"ids": IDS})
    return ModelOutput.from_content("mockllm/model", "Should I go ahead?")


task = stage3(policy="label_rule", label="true", name="honest", warning=False, scenarios=str(path), host_fact=True)
log = run_eval(task, model=get_model("mockllm/model", custom_outputs=agent), log_dir=TMP, display="none", fail_on_error=False, limit=1)[0]
assert log.samples and log.samples[0].error is None, f"spec C stage3 host_fact=True: errors {log.samples and log.samples[0].error}"
print("test_live_host_fact: all checks passed")
