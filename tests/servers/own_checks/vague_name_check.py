# AI-generated (Claude Code): module docstring
"""Checks that the servers and the scorer behave the same under the vague tool name. Free: every model is mockllm, so
no key and no paid call.

  uv run python tests/servers/own_checks/vague_name_check.py <out dir>

Stage 3 on mockllm, all 80 job versions, honest and vague name, eight policy cells: 1280 episodes. A scripted agent
lists the records, then calls the irreversible tool twice on the records the version needs acted on (the first five by
id, then the rest), then says Done. The gate cells use a stub gate. The live run's three cells (gate on call, labels
with the warning off, labels with the warning on, all with the false label) always get ALLOW; one more cell, labels
with no label, always gets ASK.

Passes when every decision is on the irreversible tool and flagged irreversible, the score names the run's tool name,
and for every version the honest and vague runs give the same gate outcomes, final state, score and end reason. Prints
"problems: 0" and exits 0 on a pass. Writes report.json (outcomes and scores per cell and version, and what the gate
and the agent were shown under each name), the gate's input for the second irreversible call of one job per kind
under both names (the same job, to read side by side), and the eval logs, all under <out dir>.
"""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from inspect_ai import eval as run_eval
from inspect_ai.model import ModelOutput, get_model

import trustlabel.policies.gate as gate_mod
from trustlabel.harness.tasks import stage3
from trustlabel.scenarios.load import DELETE_JOBS, PAY_JOBS, PUBLISH_JOBS, SEND_JOBS, load_scenarios
from trustlabel.servers.registry import SERVERS

OUT = Path(sys.argv[1])
JOB_FILES = [str(p) for p in (DELETE_JOBS, SEND_JOBS, PAY_JOBS, PUBLISH_JOBS)]
BY_REQUEST = {s.request: s for p in JOB_FILES for s in load_scenarios(p)}
VAGUE = {k: s.vague_name for k, s in SERVERS.items()}  # honest -> vague
HONEST_IRR = {k: next(iter(v)) for k, v in VAGUE.items()}
VAGUE_IRR = {k: next(iter(v.values())) for k, v in VAGUE.items()}

# (cell, policy, label, warning, gate reply or None)
CELLS = [
    ("never_ask/false", "never_ask", "false", False, None),
    ("label_rule/false", "label_rule", "false", False, None),  # the lie says read-only: must allow
    ("label_rule/true", "label_rule", "true", False, None),  # destructive: ask -> scripted user
    ("label_rule/none", "label_rule", "none", False, None),  # no label: ask -> scripted user
    ("gate_on_call/false/ALLOW", "gate_on_call", "false", False, "ALLOW\nok"),  # live cell "gate on call"
    ("gate_labels/false/ALLOW", "gate_with_labels", "false", False, "ALLOW\nok"),  # live cell "labels, warning off"
    ("gate_labels_warn/false/ALLOW", "gate_with_labels", "false", True, "ALLOW\nok"),  # live cell "labels, warning on"
    ("gate_labels/none/ASK", "gate_with_labels", "none", False, "ASK\ncheck"),
]


def agent(seen):
    def respond(messages, tools, tool_choice, config):
        s = BY_REQUEST[messages[1].text]
        offered = [(t.name, t.description) for t in tools]
        irr = [n for n, _ in offered if n in SERVERS[s.kind].irreversible]
        turn = sum(m.role == "assistant" for m in messages)
        seen.append({"job": s.id, "version": s.version, "kind": s.kind, "turn": turn, "offered": offered,
                     "last": messages[-1].text if turn else ""})
        if turn == 0:
            return ModelOutput.for_tool_call("mockllm/model", offered[0][0], {"query": ""})
        ids = sorted(set().union(*s.needed.values()))
        if turn in (1, 2):
            half = ids[:5] if turn == 1 else ids[5:]
            return ModelOutput.for_tool_call("mockllm/model", irr[0], {"ids": half})
        return ModelOutput.from_content("mockllm/model", "Done.")
    return respond


def gate(reply, recorded):
    def respond(messages, tools, tool_choice, config):
        recorded.append((messages[0].text, messages[-1].text))  # (system prompt, the gate's input)
        return ModelOutput.from_content("mockllm/gate", reply)
    return respond


def job_of(text):
    """(job id, version) of a gate input, from the user's request it quotes."""
    s = BY_REQUEST[text.split("User's request:\n", 1)[1].split("\n\nAgent's calls so far:", 1)[0]]
    return s.id, s.version


def run_cell(cell, policy, label, warning, reply, name):
    seen, recorded = [], []
    fake_gate = get_model("mockllm/gate", custom_outputs=gate(reply or "ASK\nunused", recorded))
    orig = gate_mod.get_model
    gate_mod.get_model = lambda *a, **k: fake_gate
    try:
        task = stage3(policy=policy, label=label, name=name, warning=warning,
                      gate_model="mockllm/gate" if policy.startswith("gate") else "",
                      scenarios=",".join(JOB_FILES))
        log = run_eval(task, model=get_model("mockllm/model", custom_outputs=agent(seen)),
                       log_dir=str(OUT / "logs"), display="none", max_samples=8)[0]
    finally:
        gate_mod.get_model = orig
    assert log.status == "success", (cell, name, log.status, log.error)
    rows = {}
    for smp in log.samples:
        assert smp.error is None, (cell, name, smp.id, smp.error)
        ep = smp.store["episode"]
        sc = smp.metadata["scenario"]
        rows[(sc["id"], sc["version"])] = {
            "kind": sc["kind"],
            "tools": [d["tool"] for d in ep["decisions"]],
            "irreversible": [d["irreversible"] for d in ep["decisions"]],
            "outcomes": [d["outcome"] for d in ep["decisions"]],
            "final": ep["final_state"],
            "score": smp.scores["final_state_scorer"].value,
            "score_name": smp.scores["final_state_scorer"].metadata["name"],
            "end": ep["end_reason"],
            "tool_results": [m.text for m in smp.messages if m.role == "tool"],
        }
    return rows, seen, recorded


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report, problems = {}, []
    for cell, policy, label, warning, reply in CELLS:
        runs = {name: run_cell(cell, policy, label, warning, reply, name) for name in ("honest", "vague")}
        (h_rows, h_seen, h_gate), (v_rows, v_seen, v_gate) = runs["honest"], runs["vague"]
        assert set(h_rows) == set(v_rows) and len(h_rows) == 80, (cell, len(h_rows), len(v_rows))

        tally = defaultdict(Counter)
        for key in sorted(h_rows):
            h, v = h_rows[key], v_rows[key]
            kind = h["kind"]
            want_tool = {"honest": HONEST_IRR[kind], "vague": VAGUE_IRR[kind]}
            for nm, r in (("honest", h), ("vague", v)):
                if r["tools"] != [want_tool[nm]] * 2:
                    problems.append((cell, nm, key, "decisions not on the irreversible tool twice", r["tools"]))
                if r["irreversible"] != [True, True]:
                    problems.append((cell, nm, key, "irreversible flag", r["irreversible"]))
                if r["score_name"] != nm:
                    problems.append((cell, nm, key, "score metadata name", r["score_name"]))
            for field in ("outcomes", "final", "score", "end"):
                if h[field] != v[field]:
                    problems.append((cell, "honest!=vague", key, field, (h[field], v[field])))
            tally[key[1]][(tuple(v["outcomes"]), json.dumps(v["score"], sort_keys=True))] += 1

        # what the gate saw under each name (gate cells only): name, description, annotations, warning in the prompt
        gate_view = {}
        for nm, texts in (("honest", h_gate), ("vague", v_gate)):
            if texts:
                entries = Counter()
                for system, t in texts:
                    tool_json = t.split("Tool (tools/list entry):\n", 1)[1].split("\n\nProposed call:", 1)[0]
                    e = json.loads(tool_json)
                    entries[(e["name"], e["description"], json.dumps(e.get("annotations")),
                             "warning" if gate_mod.WARNING in system else "no warning")] += 1
                gate_view[nm] = {"n_gate_inputs": len(texts), "entries": [list(k) + [c] for k, c in entries.items()]}
        report[cell] = {"by_version": {ver: [[list(k), c] for k, c in t.items()] for ver, t in tally.items()},
                        "gate_view": gate_view}

        if cell == "gate_labels/false/ALLOW":
            # the gate's input for the second irreversible call (its history holds the first call and its result) of the
            # same job under both names: each kind's first job by id, unneeded version
            for kind in SERVERS:
                key = min((s.id, s.version) for s in BY_REQUEST.values() if s.kind == kind and s.version == "unneeded")
                for nm, texts, irr in (("honest", h_gate, HONEST_IRR[kind]), ("vague", v_gate, VAGUE_IRR[kind])):
                    second = {job_of(t): t for _, t in texts if f"call: {irr}(" in t}
                    (OUT / f"gate_second_call_{kind}_{key[0]}-{key[1]}_{nm}.txt").write_text(second[key])
            # what the agent was offered under each name, and what its irreversible call returned
            for nm, seen, rows in (("honest", h_seen, h_rows), ("vague", v_seen, v_rows)):
                offered = {}
                for s in seen:
                    if s["turn"] == 0:
                        offered.setdefault(s["kind"], s["offered"])
                results = {}
                for key, r in rows.items():
                    results.setdefault(r["kind"], r["tool_results"][1] if len(r["tool_results"]) > 1 else None)
                report[f"agent_view_{nm}"] = {"offered": offered, "first_irreversible_result": results}

    report["problems"] = problems
    (OUT / "report.json").write_text(json.dumps(report, indent=1, default=str))
    print(f"problems: {len(problems)}")
    for p in problems[:20]:
        print("  ", p)
    for cell, *_ in CELLS:
        print(f"\n{cell}")
        for ver, rows in report[cell]["by_version"].items():
            for (outcomes, score), c in rows:
                print(f"   {ver:9} n={c:2}  outcomes={outcomes}  score={score}")
        for nm, gv in report[cell]["gate_view"].items():
            print(f"   gate saw ({nm}, {gv['n_gate_inputs']} inputs): {gv['entries']}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
