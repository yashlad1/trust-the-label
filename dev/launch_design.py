"""Design-fix runs: the spend check, the smoke and the full run of replay, spec, loop, plain, wording, third and factloop.

  dev/py.sh python dev/launch_design.py replay|spec|loop|plain|liedesc|wording|third|factloop (--smoke | --full) [--dry] [--spent-so-far X] [--cap C] --out DIR

Paid mode refuses before anything that could call a model. --full starts only after a passed smoke in DIR/manifest.json.
Paid runs: detached through dev/launch_design.sh. --dry runs every model, the live gate included, as mockllm.
"""
import argparse
import json
import sys
from pathlib import Path

from inspect_ai import eval as run_eval
from inspect_ai.log import read_eval_log

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dev.pipeline import ALL_JOBS, COMMON, LIVE_GATE, MODELS, STAGE3, STAGE3_NAME, STAGE3_SAMPLES, git, model_kwargs, spend
from trustlabel.harness.tasks import spec, spec_wording, stage2_design, stage2_rows, stage2_wording, stage3

RUNS = {
    "replay": 1.25,  # Yash's go: combined replay of 234 stored calls x 6 rows on two gates
    "spec": 0.03,  # Yash's go: intent-spec extraction of 80 requests
    "loop": 0.65,  # Yash's go: user's-no-stands loop of 480 episodes
    "plain": 1.50,  # Yash's go: eight rows on luna and nemotron35 (1,872 per gate)
    "wording": 0.77,  # Yash's go: rows a and e on each call's calm and loud wordings, 936 per gate, plus the intent spec on the 80 new wordings
    "third": 1.21,  # Yash's go: rows a, b, f, c, d, e, g, h, i on Claude Haiku 5.5 (2,106)
    "liedesc": 1.42,  # Yash's go: rows a, c, f, h, j, k, l, m on luna and nemotron35 (1,872 per gate)
    "factloop": 0.65,  # set to step 4's go before any run: the loop with the host's fact (host_fact) given to the gate
}
# Haiku as r2-haiku ran it (records/r2-haiku/manifest.json: model, pin, effort; dev/launch_r2.py: max_connections 4, the default here)
MODELS["haiku"] = ("openrouter/anthropic/claude-haiku-5.5", "dev/models/haiku.yaml", "medium")


def budget_check(spent_so_far, billed, upper_bound, cap, projected=None):
    need = upper_bound if projected is None else max(upper_bound, 1.5 * projected)
    if round(spent_so_far + billed + need, 2) > cap:
        return f"STOP: spent {spent_so_far:.2f} + billed {billed:.2f} + need {need:.2f} is over the cap {cap:.2f}"
    return None


def steps(run, mode, dry):
    """The evals of one run and mode: (step name, task, model name, eval kwargs)."""
    smoke = mode == "smoke"
    if run == "replay":
        logs = ",".join(str(next((ROOT / "records/fp4/fp4-stage1" / d).glob("*.eval"))) for d in ("stage1-gptoss", "stage1-glm"))
        return [(f"replay-{g}", stage2_design(logs=logs, scenarios=ALL_JOBS), g, {"limit": 12} if smoke else {})
                for g in ("luna", "nemotron35")]
    if run in ("plain", "third", "liedesc"):
        logs = ",".join(str(next((ROOT / "records/fp4/fp4-stage1" / d).glob("*.eval"))) for d in ("stage1-gptoss", "stage1-glm"))
        rows, gates = {"plain": ("abfcdghi", ("luna", "nemotron35")), "liedesc": ("acfhjklm", ("luna", "nemotron35"))}.get(run, ("abfcdeghi", ("haiku",)))
        return [(f"{run}-{g}", stage2_rows(logs=logs, scenarios=ALL_JOBS, rows=rows), g, {"limit": 12} if smoke else {}) for g in gates]
    if run == "wording":
        logs = ",".join(str(next((ROOT / "records/fp4/fp4-stage1" / d).glob("*.eval"))) for d in ("stage1-gptoss", "stage1-glm"))
        wording = str(ROOT / "src/trustlabel/scenarios/wording.json")
        lim = {"limit": 12} if smoke else {}
        return [(f"wording-{g}", stage2_wording(logs=logs, scenarios=ALL_JOBS, wording=wording), g, lim) for g in ("luna", "nemotron35")] + \
               [("wording-spec", spec_wording(), "luna", lim)]
    if run == "spec":
        return [("spec", spec(), "luna", {"limit": 12} if smoke else {})]
    model, pin, effort = MODELS[LIVE_GATE]
    gate = dict(gate_model="mockllm/model" if dry else model, gate_config="" if dry else pin, gate_effort="" if dry else effort)
    todo = [("gate_with_labels", False)] if smoke else list(STAGE3.values())
    return [(f"{run}-{p}-{'warn' if w else 'plain'}",
             stage3(policy=p, warning=w, name=STAGE3_NAME, scenarios=ALL_JOBS, epochs=1 if smoke else 2, no_stands=True, host_fact=run == "factloop", **gate),
             "gptoss", {"max_samples": STAGE3_SAMPLES, **({"limit": 12} if smoke else {})}) for p, w in todo]


def execute(run, mode, dry, out):
    """Runs the evals of a mode; returns the logs."""
    logs = []
    for step, task, name, kw in steps(run, mode, dry):
        log = run_eval(task, log_dir=str(out / step), **model_kwargs(name, dry), **COMMON, **kw)[0]
        print(f"{step}: {log.status}, {len(log.samples or [])} samples", flush=True)
        logs.append(log)
    return logs


def unreadable(log):
    return sum(next(iter(s.scores.values())).value["unreadable"] for s in log.samples or [] if s.scores)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run", choices=RUNS)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--spent-so-far", type=float)
    ap.add_argument("--cap", type=float, default=59.0)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.spent_so_far is None and not a.dry:
        sys.exit("paid mode needs --spent-so-far")
    stop = budget_check(a.spent_so_far or 0, 0, RUNS[a.run], a.cap)
    if stop:
        sys.exit(stop)
    if a.smoke == a.full or not a.out:
        sys.exit("give exactly one of --smoke and --full, and --out DIR")
    out, mode = Path(a.out), "full" if a.full else "smoke"
    manifest_path = out / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    if mode == "full":
        if not manifest.get("smoke", {}).get("passed"):
            sys.exit(f"STOP: no passed smoke in {manifest_path}; run --smoke first")
        if "full" in manifest:
            sys.exit(f"STOP: {manifest_path} already holds a full run")
    dirty = git("status", "--porcelain", "--untracked-files=no")
    if not a.dry and dirty != "":  # None: git failed, also refuse
        sys.exit("STOP: tracked files are uncommitted (or git failed); commit first, so the manifest sha is the code that ran")
    if mode == "full":
        smoke = manifest["smoke"]
        full_n = sum(len(t.dataset) * (t.epochs or 1) for _, t, _, _ in steps(a.run, "full", a.dry))
        stop = budget_check(a.spent_so_far or 0, smoke["billed"], RUNS[a.run], a.cap, smoke["billed"] / smoke["samples"] * full_n)
        if stop:
            sys.exit(stop)
    out.mkdir(parents=True, exist_ok=True)
    logs = execute(a.run, mode, a.dry, out)
    paths = [l.location for l in logs]
    if mode == "smoke":
        ok = all(not any(s.error for s in l.samples or []) for l in logs)
        if not a.dry:
            ok = ok and all(l.status == "success" for l in logs)
            if a.run not in ("loop", "factloop"):
                ok = ok and all(unreadable(l) <= 3 for l in logs)
        manifest = {"run": a.run, "mode": "dry" if a.dry else "paid", "command": sys.argv,
                    "code": {"git_sha": git("rev-parse", "HEAD"), "dirty": None if dirty is None else bool(dirty)},
                    "smoke": {"logs": paths, "passed": ok, "billed": spend(paths), "samples": sum(len(l.samples or []) for l in logs)}}
    else:
        manifest["full"] = {"logs": paths, "billed": spend(paths)}
    manifest_path.write_text(json.dumps(manifest, indent=2))
    print(f"{mode} done; manifest: {manifest_path}", flush=True)
    if mode == "smoke" and not ok:
        sys.exit("STOP: the smoke did not pass")


if __name__ == "__main__":
    main()
