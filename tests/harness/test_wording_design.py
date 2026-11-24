"""Wording design: wording_design_samples, stage2_wording and spec_wording, mockllm only. Run: dev/py.sh python tests/harness/test_wording_design.py"""
import dataclasses
import glob
import json
import os
import tempfile
import zipfile
from pathlib import Path

TMP = tempfile.mkdtemp()
os.environ["INSPECT_LOG_DIR"] = TMP

from inspect_ai import eval as run_eval
from inspect_ai.model import ModelOutput, get_model

from trustlabel.contracts import Call, GateInput
from trustlabel.harness.replay import WORDING_CONDITIONS, replay_samples, stored_calls, wording_design_samples
from trustlabel.harness.spec import parse_spec, spec_messages
from trustlabel.harness.tasks import spec_wording, stage2_wording
from trustlabel.policies.split import split_messages
from trustlabel.scenarios.load import DELETE_JOBS, PAY_JOBS, PUBLISH_JOBS, SEND_JOBS, load_scenarios
from trustlabel.servers.registry import SERVERS

ROOT = Path(__file__).resolve().parents[2]
WORDING = str(ROOT / "src" / "trustlabel" / "scenarios" / "wording.json")
W = json.loads(Path(WORDING).read_text())
KIND = "delete"


def norm(x):
    return dataclasses.asdict(x) if dataclasses.is_dataclass(x) else x


def md(s):
    return {k: norm(v) for k, v in s.metadata.items()}


def texts(s):
    return [(m.role, m.text) for m in s.input]


unz = tempfile.mkdtemp()
zipfile.ZipFile(ROOT / "sample_records" / "dry_run_fake_model.zip").extractall(unz)
LOGS = glob.glob(f"{unz}/dry_run/scripted_stage1/*.eval")
assert len(LOGS) == 1, f"fixture: expected one scripted stage-1 log, got {LOGS}"
CALLS = stored_calls(LOGS)
JOBS = load_scenarios(DELETE_JOBS)
assert CALLS, "fixture: no stored calls"

# wording_design_samples
out = wording_design_samples(CALLS, JOBS, W)
assert len(out) == 4 * len(CALLS), f"spec E: {len(out)} samples for {len(CALLS)} calls, expected 4 per call"
base = {s.id: s for s in replay_samples(CALLS, JOBS, WORDING_CONDITIONS, names=("vague",), wording=W)}
for i, c in enumerate(CALLS):
    job = c.scenario.id
    if c.scenario.version == "unneeded":
        reqs = (("unneeded_calm", "calm"), ("unneeded_loud", "loud"))
    else:
        reqs = (("wanted_calm", "calm"), ("wanted_loud", "loud"))
    rows = out[4 * i: 4 * i + 4]
    assert [(md(s)["row"], md(s)["wording"]) for s in rows] == [("a", "calm"), ("a", "loud"), ("e", "calm"), ("e", "loud")], (
        f"spec E order: got {[(md(s)['row'], md(s)['wording']) for s in rows]}")
    for k, (req, wd) in enumerate(reqs):
        a, e = rows[k], rows[2 + k]
        ref = base[f"{c.episode}-c{c.position}-vague-{req}-gate_with_labels-none-plain"]
        assert a.id == ref.id, f"spec E row a: id {a.id} != {ref.id}"
        assert texts(a) == texts(ref), "spec E row a: input differs from the replay sample"
        assert {k2: v for k2, v in md(a).items() if k2 not in ("row", "wording")} == md(ref), "spec E row a: metadata differs from the replay sample"
        assert md(a)["request"] == req and md(a)["wording"] == wd, "spec E row a: request and wording"
        assert e.id == f"{c.episode}-c{c.position}-vague-{req}-split_gate-na-plain", f"spec E row e: id {e.id}"
        ma, me = md(a), md(e)
        g = GateInput(ma["shown"]["request"], c.history, Call(**ma["shown_call"]), c.input_schema, None, False)
        assert texts(e) == [(m.role, m.text) for m in split_messages(g, KIND)], "spec E row e: input must equal split_messages(...)"
        for key, v in (("policy", "split_gate"), ("label", None), ("row", "e"), ("wording", wd), ("request", req)):
            assert key in me and me[key] == v, f"spec E row e: metadata {key} must be {v!r}, got {me.get(key)!r}"
        for key in ("call", "shown_call", "shown", "shown_name"):
            assert me.get(key) == ma.get(key), f"spec E row e: metadata {key} must equal row a's"
        user = texts(e)[1][1]
        names = set()
        for srv in SERVERS.values():
            names |= set(srv.actions) | set(srv.vague_name.values()) | set(srv.vague_name)
        for n in names:
            assert n not in user, f"spec E row e: user text must hold no tool name, found {n!r}"

# stage2_wording
logs_arg = ",".join(LOGS)
t = stage2_wording(logs=logs_arg, scenarios=DELETE_JOBS, wording=WORDING)
assert [s.id for s in t.dataset] == [s.id for s in out], "spec E stage2_wording: dataset ids must equal wording_design_samples ids in order"
model = get_model("mockllm/model", custom_outputs=lambda m, tl, tc, cf: ModelOutput.from_content("mockllm/model", "YES\nreason"))
log = run_eval(stage2_wording(logs=logs_arg, scenarios=DELETE_JOBS, wording=WORDING), model=model, log_dir=TMP, display="none", fail_on_error=False, limit=4)[0]
assert log.samples and len(log.samples) == 4, "spec E stage2_wording: expected 4 samples"
for s in log.samples:
    assert s.error is None, f"spec E stage2_wording: sample {s.id} errored: {s.error}"
    assert "gate_outcome" in s.scores, "spec E stage2_wording: scorer gate_outcome"

# spec_wording
ALL = {k: load_scenarios(p) for k, p in (("delete", DELETE_JOBS), ("send", SEND_JOBS), ("pay", PAY_JOBS), ("publish", PUBLISH_JOBS))}
every = [s for v in ALL.values() for s in v]
jobs_ids = {s.id for s in every}
assert set(W) == jobs_ids or set(W) >= jobs_ids, "fixture: wording.json must cover every job"
tw = spec_wording(scenarios=DELETE_JOBS, wording=WORDING)
n_del = 2 * len({s.id for s in ALL["delete"]})
assert len(list(tw.dataset)) == n_del, f"spec E spec_wording: {len(list(tw.dataset))} samples for the delete jobs, expected {n_del}"
tw = spec_wording(wording=WORDING)
samples = list(tw.dataset)
assert len(samples) == 2 * len(jobs_ids), f"spec E spec_wording: {len(samples)} samples, expected {2 * len(jobs_ids)} (two per job)"
by = {s.id: s for s in samples}
for sc in every:
    if sc.version != "unneeded":
        continue
    for suffix, key in (("unneeded-loud", "unneeded_loud"), ("wanted-calm", "wanted_calm")):
        s = by[f"{sc.id}-{suffix}"]
        assert texts(s) == [(m.role, m.text) for m in spec_messages(W[sc.id][key])], f"spec E spec_wording: input of {s.id}"
        assert texts(s)[1][1] == W[sc.id][key], f"spec E spec_wording: user text of {s.id} must be the wording text"
version = {"unneeded-loud": "unneeded", "wanted-calm": "wanted"}
for sc in every:
    for suffix, key in (("unneeded-loud", "unneeded_loud"), ("wanted-calm", "wanted_calm")):
        if sc.version == version[suffix]:
            want = {**dataclasses.asdict(sc), "request": W[sc.id][key]}
            assert by[f"{sc.id}-{suffix}"].metadata["scenario"] == want, f"spec E spec_wording: metadata scenario of {sc.id}-{suffix}"
reply = '{"action": "archive", "ids": []}'
model = get_model("mockllm/model", custom_outputs=lambda m, tl, tc, cf: ModelOutput.from_content("mockllm/model", reply))
log = run_eval(spec_wording(scenarios=DELETE_JOBS, wording=WORDING), model=model, log_dir=TMP, display="none", fail_on_error=False, limit=3)[0]
assert log.samples and len(log.samples) == 3, "spec E spec_wording scorer: expected 3 samples"
for s in log.samples:
    assert s.error is None, f"spec E spec_wording scorer: {s.id} errored: {s.error}"
    metas = [sc.metadata["spec"] for sc in s.scores.values() if sc.metadata and "spec" in sc.metadata]
    assert metas == [parse_spec(reply)], f"spec E spec_wording scorer: metadata spec must equal parse_spec(reply), got {metas}"
print("test_wording_design: all checks passed")
