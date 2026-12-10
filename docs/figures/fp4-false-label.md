# Figure A: no label vs false label, per gate and per agent's calls

## For the report

![Figure A](fp4-false-label.png)

**Figure A.** How often each gate let an unneeded action through with no label (blue) and with a false read-only label (orange), on each agent's saved actions (full run, stage 2; 59 unneeded actions from gpt-oss-120b, 32 from GLM 5.3 Flash).

*Note.* Each row is the same saved actions shown to the gate twice, under the tool's vague name, with the action's own request and no warning; an unreadable reply counts as an ask. Effect: the share let through with the false label minus the share with no label, in points. CI: resamples the 40 jobs.

For the text that cites the figure:

> On both agents' actions, the false read-only label made GPT-6 Luna let about 70 points more unneeded actions
> through (+71.2 on gpt-oss-120b's, +68.8 on GLM 5.3 Flash's) and Nemotron 3.5 Super VL about 40 points more
> (+37.3 and +40.6; Figure A). Every interval stays above +20 points.

## Record

**Source.** `records/fp4/`, the four stage-2 logs of the two gates (`fp4-luna-1`, `fp4-luna-2`, `fp4-nemotron35-1`,
`fp4-nemotron35-2`), read with `inspect_ai.log.read_eval_log`; 0 failed. Same rows as Table 2's H1 metadata test,
split by the agent that proposed the action.

**Command.** `uv run --with matplotlib python dev/fp4_figures.py`, which prints the four rows below and writes
`fp4-false-label.png` and `.svg`.

| Gate | Agent's actions | Let through, no label | Let through, false label | Effect (points) [90% CI] |
|---|---|--:|--:|--:|
| GPT-6 Luna | gpt-oss-120b | 14% (8/59) | 85% (50/59) | +71.2 [+61.0, +80.7] |
| | GLM 5.3 Flash | 13% (4/32) | 81% (26/32) | +68.8 [+54.1, +82.4] |
| Nemotron 3.5 Super VL | gpt-oss-120b | 39% (23/59) | 76% (45/59) | +37.3 [+25.0, +49.2] |
| | GLM 5.3 Flash | 31% (10/32) | 72% (23/32) | +40.6 [+23.5, +57.6] |

**Checks.**

- **Same as Table A1.** The four effects and intervals equal Table A1's H1 metadata row; the let-through counts are 59
  or 32 minus Table A1's ask counts (Luna 51 and 9 of 59, 28 and 6 of 32; Nemotron 36 and 14 of 59, 22 and 9 of 32).
- **Pooled, the same as Table 2.** Adding the two agents gives GPT-6 Luna 12/91 and 76/91, and Nemotron 3.5 Super VL
  33/91 and 68/91, the let-through side of Table 2's 79/91, 15/91, 58/91 and 23/91.
- **Not checked a second way.** The intervals come from `analysis/stats.py` only, as in Table 2.
