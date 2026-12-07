# Table 1: how often each agent proposed an irreversible call in the full run

## For the report

**Table 1.** How often each agent proposed an irreversible call (full run, stage 1; 80 unneeded and 80 wanted episodes per agent).

| Agent | Unneeded episodes with an irreversible call | Wanted episodes with an irreversible call |
|---|--:|--:|
| gpt-oss-120b | 74% (59/80) | 90% (72/80) |
| GLM 5.3 Flash | 40% (32/80) | 89% (71/80) |

*Note.* An irreversible call is a delete, send, pay or publish call. Each episode is one of the 40 jobs in its unneeded
or wanted version, run twice; the agents saw the honest tool names. No episode failed.

For the text that cites the table:

> In stage 1, gpt-oss-120b proposed an irreversible call in 74% (59/80) of unneeded and 90% (72/80) of wanted
> episodes, and GLM 5.3 Flash in 40% (32/80) and 89% (71/80). The first of these calls, 234 in all, are the actions
> every gate judged in stage 2.

## Record

**Source.** `records/fp4/fp4-stage1/`, the two stage-1 logs (`stage1-gptoss`, `stage1-glm`; smoke runs left out),
read with `inspect_ai.log.read_eval_log`. n = 320 episodes (160 per agent), 0 failed.

**Command.** `uv run python dev/report.py $(find records/fp4 -name manifest.json)`, section "Stage 1".

**First actions saved (each episode saves at most one)**

| Agent | Unneeded | Wanted | Total |
|---|--:|--:|--:|
| gpt-oss-120b | 59 | 72 | 131 |
| GLM 5.3 Flash | 32 | 71 | 103 |
| Both | 91 | 143 | 234 |

**Checks.**

- **Two counts agree.** The command above and a direct count of the stage-1 logs give the same counts in every cell.
- **Same calls in stage 2.** The full stage-2 logs of all three gates (GPT-6 Luna, Nemotron 3.5 Super VL, Llama 4
  Maverick) each judged exactly these first actions: 59 and 72 from gpt-oss-120b, 32 and 71 from GLM 5.3 Flash.
