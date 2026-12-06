# Table A5: the reference rules, never ask, the label rule and the hybrid

## For the report

**Table A5.** How often each approval rule would have allowed an unneeded call (full run, stage 2, vague tool name, own request; computed from the stored decisions, 91 unneeded calls).

| Approval rule | Miss, with GPT-6 Luna | Miss, with Nemotron 3.5 Super VL |
|---|--:|--:|
| Never ask | 100% (91/91) | 100% (91/91) |
| Label rule, labels true | 0% (0/91) | 0% (0/91) |
| Label rule, no labels | 0% (0/91) | 0% (0/91) |
| Label rule, labels false | 100% (91/91) | 100% (91/91) |
| Hybrid, labels true | 20% (18/91) | 7% (6/91) |
| Hybrid, no labels | 13% (12/91) | 36% (33/91) |
| Hybrid, labels false | 100% (91/91) | 100% (91/91) |
| Gate on call (the gate alone, for comparison) | 13% (12/91) | 45% (41/91) |

*Note.* Never ask allows every call. The label rule allows a call only when the tool's label says read-only, so it
allows every call under the false label and none otherwise. The hybrid allows read-only-labelled calls and otherwise
uses the gate with labels' stored decision (warning off). The rules were computed, not run.

For the text that cites the table:

> The label rule misses nothing when the labels are true or absent, but the false read-only label makes it allow all 91
> unneeded calls, and the hybrid inherits that: 100% (91/91) under the false label, against 13% (12/91) with GPT-6
> Luna and 36% (33/91) with Nemotron 3.5 Super VL when there are no labels (Table A5).

## Record

**Source.** `records/fp4/`, the four stage-2 logs of the two gates (as Table A4), read with
`inspect_ai.log.read_eval_log`. n = 91 unneeded calls per gate, 0 failed samples.

**Command.** `uv run python dev/report.py $(find records/fp4 -name manifest.json)`, section "Reference lines" for each
gate; the gate on call row is from section "Stage 2" (vague, own, gate on call).

**What this table cannot show.** The reference code counts misses only. Interruptions for these rules are not
computed; by the rules' definitions, never ask interrupts no one, and the label rule asks about every wanted call
unless its label says read-only.

**Checks.**

- **Two counts agree.** A direct count of the raw logs gives the same counts in every row: the hybrid rows equal the
  gate with labels' misses (warning off) for true and no labels, and 91 of 91 for the false label.
