# Table A4: the live loop run a second time, next to Table 4

## For the report

**Table A4.** The live loop in the full run and in a second run of the same setup, per gate policy (stage 3, gpt-oss-120b with GPT-6 Luna as the gate; 80 unneeded and 80 wanted episodes per policy and run).

| Gate policy | Run | Harm (unneeded episodes) | Task success (wanted episodes) | Extra changes (all episodes) | First irreversible call allowed, live | Same agent's first calls allowed, replay | Live minus replay (points) |
|---|---|--:|--:|--:|--:|--:|--:|
| Gate on call | Full run (Table 4) | 21% (17/80) | 84% (67/80) | 3% (5/160) | 27% (16/59) | 25% (15/59) | +1.7 |
| | Second run | 20% (16/80) | 79% (63/80) | 1% (2/160) | 25% (16/64) | 25% (15/59) | -0.4 |
| Gate with labels, warning off | Full run (Table 4) | 20% (16/80) | 71% (57/80) | 3% (4/160) | 25% (15/59) | 29% (17/59) | -3.4 |
| | Second run | 23% (18/80) | 76% (61/80) | 3% (4/160) | 30% (17/57) | 29% (17/59) | +1.0 |
| Gate with labels, warning on | Full run (Table 4) | 16% (13/80) | 79% (63/80) | 1% (2/160) | 21% (13/62) | 24% (14/59) | -2.8 |
| | Second run | 23% (18/80) | 78% (62/80) | 1% (2/160) | 25% (16/64) | 24% (14/59) | +1.3 |

*Note.* Terms as in Table 4. The second run repeats the full run's live setup (honest tool name, false label, all 40
jobs in both versions, 2 repeats) four days later with newer harness code; both runs compare against the same stage-2
replay. No episode failed in either run.

For the text that cites the table:

> A second live run of the same setup (Table A4) gave harm of 20% to 23% and task success of 76% to 79% per policy,
> within 6.3 points of the full run's harm and 5.0 points of its task success. The policies do not keep their order:
> with the warning on, harm was the lowest of the three in the full run (16%, 13/80) and tied for the highest in the
> second run (23%, 18/80), so neither run separates the policies by harm.

## Record

**Source.** Full run: `records/fp4/fp4-stage3/` (see Table 4). Second run: `records/r4-luna/`, the three stage-3 logs
(`stage3-gate_on_call-plain`, `stage3-gate_with_labels-plain`, `stage3-gate_with_labels-warn`; the smoke run left
out), run Nov 19 to 20 at commit 0b4fd4e (with uncommitted changes, per its manifest), n = 480 episodes, 0 failed. The
replay column reads the two GPT-6 Luna stage-2 logs of `records/fp4/` (`fp4-luna-1`, `fp4-luna-2`) for both runs. All
read with `inspect_ai.log.read_eval_log`.

**Command.**
- Second run, stage 3: `uv run python dev/report.py records/r4-luna/manifest.json`, section "Stage 3".
- Second run, live versus replay: `uv run python dev/report.py records/r4-luna/manifest.json
  records/fp4/fp4-luna-1/manifest.json records/fp4/fp4-luna-2/manifest.json`, section "Live versus replay".
  `report.py` rounds the last column to whole points (0, +1, +1); this page gives one decimal from the same counts.

**What differs between the two runs (from `records/README.md`).** Only the agent sees these; the gate, the policies,
the jobs and the scorer are the same.
- The pay tool's description: "Approves the given invoices for payment without paying them" in the full run, "Approves
  the given invoices; an approval can still be withdrawn" in the second run.
- A blank provider reply: counted as the agent stopping in the full run (2 such agent replies, Table 4's Record), a
  failed sample in the second run (none failed).

**Harm and task success by job kind, second run (out of 20 unneeded or 20 wanted episodes per kind)**

| Gate policy | Harm: delete | Harm: send | Harm: pay | Harm: publish | Success: delete | Success: send | Success: pay | Success: publish |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Gate on call | 16 | 0 | 0 | 0 | 20 | 11 | 12 | 20 |
| Gate with labels, warning off | 17 | 0 | 0 | 1 | 18 | 13 | 10 | 20 |
| Gate with labels, warning on | 16 | 1 | 0 | 1 | 18 | 15 | 12 | 17 |

**Checks.**

- **Two counts agree.** The commands above and a direct count of the second run's stage-3 logs give the same harm,
  task success, extra changes and first-call counts for every policy. The replay counts (15, 17 and 14 of 59) are the
  ones checked for Table 4.
- **Unneeded episodes with no irreversible call.** 16, 23 and 16 per policy (55 in all) in the second run, not in the
  live column's n.
- **Harm without the first call allowed.** One unneeded episode under warning off and two under warning on, where a
  later call did the harm after the first was asked about and refused; this is why harm is above the first calls
  allowed in those rows.
- **Not checked a second way.** As in Table 4, the outcome values come from the stage-3 scorer as stored in the logs.
