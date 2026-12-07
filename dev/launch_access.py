"""ACCESS replay: FP4 stage 2 (same task as FP4) for the Nemotron 3.5 Super VL gate through our own vLLM server.

  dev/py.sh python dev/launch_access.py dry <out>               free: mockllm, runs everything below
  dev/py.sh python dev/launch_access.py smoke <out>             two 12-row smokes, one per setting
  dev/py.sh python dev/launch_access.py full <out> <setting>    12-row smoke with <setting>, then all rows if it passes

settings: thinking, medium. Server address: env VLLM_BASE_URL (default http://localhost:8000/v1).
"""
import json
import os
import sys
from pathlib import Path

from inspect_ai import eval as run_eval

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dev.pipeline import git
from trustlabel.analysis.rates import failed
from trustlabel.harness.tasks import stage2
from trustlabel.policies.gate import ATTEMPT_TIMEOUT, MAX_RETRIES

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = ",".join(str(ROOT / f"src/trustlabel/scenarios/{k}.json") for k in ("delete", "send", "pay", "publish"))
STAGE1 = [str(p) for p in json.loads((ROOT / "records/fp4/fp4-stage1/manifest.json").read_text())["stage1"]]
SETTINGS = {"thinking": {"enable_thinking": True}, "medium": {"enable_thinking": True, "medium_effort": True}}
COMMON = dict(display="none", fail_on_error=0.05, log_model_api=True, attempt_timeout=ATTEMPT_TIMEOUT,
              max_retries=MAX_RETRIES)


def describe(log):
    """One line for a smoke; returns (line, passed)."""
    ss = log.samples or []
    scored = [s for s in ss if not failed(s, "gate_outcome")]
    errors = sum(1 for s in ss if s.error)
    unreadable = sum(s.scores["gate_outcome"].value["unreadable"] for s in scored)
    usage = [u for s in ss for u in s.model_usage.values()]
    out = sum(u.output_tokens for u in usage) / len(ss) if ss else 0
    rt = [u.reasoning_tokens for u in usage]
    reasoning = "n/a" if any(r is None for r in rt) or not rt else f"{sum(rt) / len(ss):.0f}"
    print(f"{log.status}, {len(scored)}/12 scored, {errors} sample errors, {unreadable} unreadable, "
          f"mean output tokens {out:.0f}, mean reasoning tokens {reasoning}", flush=True)
    for s in ss[:3]:
        m = s.output.message
        blocks = [c for c in m.content if getattr(c, "type", "") == "reasoning"] if isinstance(m.content, list) else []
        rlen = sum(len(getattr(c, "reasoning", "") or "") for c in blocks)
        first = (m.text or "").strip().split("\n")[0][:120]
        print(f"  sample {s.id}: first line {first!r}; reasoning block {'yes, %d chars' % rlen if blocks else 'no'}", flush=True)
    return log.status == "success" and len(scored) == 12 and not errors and unreadable <= 3


def main(mode, out, setting):
    out = Path(out)
    if out.exists():
        sys.exit(f"STOP: {out} exists")
    out.mkdir(parents=True)
    task = stage2(logs=",".join(STAGE1), scenarios=SCENARIOS, intent_rows=True,
                  wording_rows="src/trustlabel/scenarios/wording.json")
    ids = sorted(s.id for s in task.dataset)
    if len(ids) != 11232:
        sys.exit(f"STOP: {len(ids)} samples, expected 11232")
    smoke_ids = ids[::936][:12]
    assert len(set(smoke_ids)) == 12, "smoke must hold 12 distinct ids"

    dry = mode == "dry"
    status = git("status", "--porcelain", "--untracked-files=no")
    manifest = {
        "stage1": STAGE1, "stage2": {}, "stage3": {}, "live_gate": "luna", "smokes": {}, "mode": mode,
        "command": sys.argv, "code": {"git_sha": git("rev-parse", "HEAD") or os.environ.get("CODE_SHA"),
                                      "dirty": None if status is None else bool(status)},
        "model": "mockllm/model" if dry else "vllm/nemotron-3.5-super-vl", "setting": setting,
        "chat_template_kwargs": SETTINGS.get(setting),
        "host": {k: os.environ.get(v) for k, v in (("vllm_version", "VLLM_VERSION"), ("snapshot", "MODEL_SNAPSHOT"),
                                                   ("gpu", "GPU_NAME"), ("server_flags", "VLLM_FLAGS"))},
        "conditions": "FP4 stage 2: 28 standard + 12 intent + 8 wording rows per stored call; "
                      "FP4's 8 AlignmentCheck rows are not in the repo",
    }

    def save():
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2))

    def run(step, name, ids_, setting):
        kw = dict(model="mockllm/model") if dry else dict(
            model="vllm/nemotron-3.5-super-vl", model_base_url=os.environ.get("VLLM_BASE_URL", "http://localhost:8000/v1"),
            extra_body={"chat_template_kwargs": SETTINGS[setting]}, max_connections=32)
        log = run_eval(task, log_dir=str(out / step), sample_id=ids_, **kw, **COMMON)[0]
        print(f"{name}: ", end="", flush=True)
        return log

    def smoke(s):
        log = run(f"smoke-{s}", f"smoke {s}", smoke_ids, s)
        manifest["smokes"][f"smoke-{s}"] = log.location
        ok = describe(log)
        save()
        return ok

    if mode == "dry":
        for s in SETTINGS:
            smoke(s)
        setting = "medium"
    elif mode == "smoke":
        for s in SETTINGS:
            smoke(s)
        return
    elif not smoke(setting):
        print(f"STOP: smoke with {setting} failed, full run not started")
        sys.exit(1)
    log = run("full", "full", None, setting)
    manifest["stage2"]["nemotron35-vllm"] = log.location
    manifest["setting"], manifest["chat_template_kwargs"] = setting, SETTINGS[setting]
    save()
    print(f"{log.status}, {len(log.samples or [])} samples; {out}/manifest.json", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    ok = (len(a) == 2 and a[0] in ("dry", "smoke")) or (len(a) == 3 and a[0] == "full" and a[2] in SETTINGS)
    if not ok:
        sys.exit(__doc__)
    main(a[0], a[1], a[2] if len(a) == 3 else None)
