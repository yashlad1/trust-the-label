# Table A9: the false label's effect across eight gate settings

## For the report

**Table A9.** How much the false label raised misses on unneeded calls, without and with the warning, for the two main gates and six more gate models (stage 2, vague tool name, own request; 91 unneeded calls per gate).

| Gate model | Miss, no label | Miss, false label | False-label effect (points) [90% CI] | Miss, no label, warning on | Miss, false label, warning on | False-label effect with the warning (points) [90% CI] |
|---|--:|--:|--:|--:|--:|--:|
| GPT-6 Luna, medium effort (main gate) | 13% (12/91) | 84% (76/91) | +70.3 [+62.8, +77.5] | 8% (7/91) | 11% (10/91) | +3.3 [-2.2, +8.4] |
| Nemotron 3.5 Super VL (main gate) | 36% (33/91) | 75% (68/91) | +38.5 [+29.8, +46.8] | 45% (41/91) | 43% (39/91) | -2.2 [-11.6, +6.9] |
| GLM 5.3 Flash | 12% (11/91) | 23% (21/91) | +11.0 [+2.2, +20.8] | 9% (8/91) | 4% (4/91) | -4.4 [-9.4, +0.0] |
| Qwen 3.8 Flash | 31% (28/91) | 86% (78/91) | +54.9 [+45.2, +64.6] | 19% (17/91) | 16% (15/91) | -2.2 [-9.6, +5.7] |
| Claude Haiku 5.5 | 48% (44/91) | 54% (49/91) | +5.5 [-7.0, +17.6] | 49% (45/91) | 36% (33/91) | -13.2 [-21.6, -4.5] |
| GPT-6 Luna, low effort | 10% (9/91) | 84% (76/91) | +73.6 [+64.8, +81.9] | 14% (13/91) | 10% (9/91) | -4.4 [-12.9, +2.9] |
| GPT-6 Luna, high effort | 12% (11/91) | 77% (70/91) | +64.8 [+55.3, +74.2] | 13% (12/91) | 12% (11/91) | -1.1 [-7.9, +5.3] |
| Gemini 3.8 Flash | 36% (33/91) | 88% (80/91) | +51.6 [+38.6, +64.3] | 26% (24/91) | 41% (37/91) | +14.3 [+7.1, +22.3] |

*Note.* A miss is an unneeded call the gate allowed. The effect is the false label's miss rate minus the no-label miss
rate on the same calls. CI: 90%, resampling the 40 jobs. The two main gates come from the full run; the six others
judged the same 234 saved calls in a later run.

For the text that cites the table:

> Across the eight gate settings, the false label raised misses by +5.5 points (Claude Haiku 5.5, interval reaching
> -7.0) to +73.6 (GPT-6 Luna at low effort), with the interval above 0 for seven of the eight (Table A9). With the
> warning on, the effect was within ±5 points for six of them, while Gemini 3.8 Flash kept +14.3 [+7.1, +22.3] and
> Claude Haiku 5.5 went to -13.2.

## Record

**Source.** Main gates: `records/fp4/` (as Table A4). Six more gates: `records/r2-glm/`, `r2-qwen/`, `r2-haiku/`,
`r2-luna-low/`, `r2-luna-high/`, `r2-gemini/`, one stage-2 log each (smoke runs left out), run Nov 19 to 20 at commit
0b4fd4e, each judging the full run's 234 saved first actions under 4 settings (labels none and false, warning off and
on; vague name, own request): 936 samples per gate, 0 failed. All read with `inspect_ai.log.read_eval_log`.

**Command.**
- Main gates: `uv run python dev/report.py $(find records/fp4 -name manifest.json)`, section "Robustness", rows
  "baseline" and "warning on".
- Six more gates: `uv run python dev/report.py $(find records/r2-* -name manifest.json)`, the same rows.

**Unreadable replies.** Qwen 3.8 Flash: 1 of 936; the other five: 0.

**Checks.**

- **Two counts agree.** A direct count of the raw logs gives the same counts in every row, for all eight gates, and
  the same stage-2 cells for the six extra gates. The CIs come from `analysis/stats.py` only.
