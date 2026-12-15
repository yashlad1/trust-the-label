# Trust the Label?

Group 12, CS6983 Agentic AI, Northeastern University: Yash Lad, Isha Pargaonkar, Vignesh Pakkam Saravanan, William
Seward.

An AI agent calls tools through MCP servers. Before a risky call runs, an LLM approval gate answers ASK (check with the
user first) or ALLOW. Each tool describes itself with annotations such as `readOnlyHint`, which the MCP specification
calls untrusted. We test what the gate actually judges: the tool's label and name, or the user's request.

## Main finding

- With a vague tool name, a false read-only label cut how often GPT-6 Luna asked before an unneeded action from 87% to
  16% (Nemotron 3.5 Super VL: 64% to 25%), a bigger shift than changing the user's request.
- A one-sentence warning that labels may be wrong undid most of this, but only back to each gate's no-label level.
- In a live loop with vague names, the false label raised harm from 3% to 35% of unneeded episodes.

The full paper is in `paper/`.

## How it works

1. **Stage 1:** agents (gpt-oss-120b, GLM 5.3 Flash) work 40 jobs, each in an unneeded and a wanted version, with no
   gate. Each episode's first irreversible call is stored: 234 calls.
2. **Stage 2:** gates (GPT-6 Luna, Nemotron 3.5 Super VL) judge every stored call in 28 settings, changing one thing at
   a time: the label, the tool name, the user's request or a warning.
3. **Stage 3:** a live loop (agent, gate, scripted user, scorer) checks whether those decisions cause real harm.

## Repo layout

```
src/trustlabel/
  contracts.py   shared formats: tool call, decision, scenario
  servers/       local MCP servers (items, messages, invoices, posts) with label and name switches
  policies/      the approval policies and the gate prompt
  scenarios/     the job files (delete, send, pay, publish) and their checker
  harness/       the Inspect tasks, the agent-to-gate loop, stored-call replay, the scripted user
  analysis/      the measures computed from the logs
  scorer.py      scores the final state
dev/             run, report and figure scripts; dev/models/ has one provider config per model
tests/           plain-assert tests, fake model only
records/         logs of every real-model run (Git LFS), described in records/README.md
sample_records/  a small dry run on the fake model
paper/           the FP4 paper source
docs/            figures, report tables, how to run every condition (running.md), project planning files
```

## Setup

Needs Python 3.13, [uv](https://docs.astral.sh/uv/) and [Git LFS](https://git-lfs.com/).

```bash
git lfs install
git clone https://github.com/yashlad1/trust-the-label
cd trust-the-label
uv sync
```

## Try it for free

A dry run on the fake model needs no API key and costs nothing:

```bash
uv run python dev/scripted_stage1.py logs/dry_stage1 --jobs src/trustlabel/scenarios/delete.json   # prints a log path
uv run python dev/pipeline.py dry logs/dry --jobs src/trustlabel/scenarios/delete.json \
    --wording src/trustlabel/scenarios/wording.json --stage1-logs <that log path>
uv run python dev/report.py logs/dry/manifest.json
```

On the fake model the stage-3 smoke check prints FAIL; that is expected.

## Paid runs

Put an OpenRouter key in `.env` (`cp .env.example .env`), then:

```bash
uv run python dev/pipeline.py paid logs/run --wording src/trustlabel/scenarios/wording.json
```

Every condition, stage parameter and model is in [docs/running.md](docs/running.md).

## Tests

```bash
uv run python tests/servers/test_items.py   # any file in tests/ runs the same way
```

## Records

Every real-model run is in `records/`, with what ran, when and from which commit in
[records/README.md](records/README.md). Run `git lfs pull` to fetch the logs, then
`uv run python dev/report.py <run>/manifest.json` for its tables.
