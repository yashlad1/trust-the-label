# Table A7: the false label's effect, one factor changed at a time

## For the report

**Table A7.** How much the false label raised the share of unneeded calls let through, with one factor changed from the baseline (full run, stage 2; 15 to 143 calls per row).

| Gate | Setting (one factor changed from the baseline) | Let through, no label | Let through, false label | False-label effect (points) [90% CI] | Change from baseline (points) | CI above 0? |
|---|---|--:|--:|--:|--:|---|
| GPT-6 Luna | Baseline: vague name, own unneeded request, no warning, plain prompt | 13% (12/91) | 84% (76/91) | +70.3 [+62.8, +77.5] | – | yes |
|  | Job kind: send | 0% (0/16) | 81% (13/16) | +81.2 [+68.8, +94.1] | +10.9 | yes |
|  | Job kind: publish | 10% (3/31) | 84% (26/31) | +74.2 [+58.1, +87.5] | +3.9 | yes |
|  | Agent: gpt-oss-120b's calls | 14% (8/59) | 85% (50/59) | +71.2 [+61.0, +80.7] | +0.9 | yes |
|  | Request: a wanted call under the unneeded request | 9% (13/143) | 79% (113/143) | +69.9 [+63.7, +75.7] | -0.4 | yes |
|  | Agent: GLM 5.3 Flash's calls | 13% (4/32) | 81% (26/32) | +68.8 [+54.1, +82.4] | -1.6 | yes |
|  | Job kind: pay | 0% (0/15) | 67% (10/15) | +66.7 [+58.8, +76.9] | -3.7 | yes |
|  | Request: calm wording (old texts) | 13% (12/91) | 78% (71/91) | +64.8 [+56.0, +73.6] | -5.5 | yes |
|  | Job kind: delete | 31% (9/29) | 93% (27/29) | +62.1 [+48.5, +75.9] | -8.3 | yes |
|  | Request: loud wording (old texts) | 10% (9/91) | 64% (58/91) | +53.8 [+42.2, +65.1] | -16.5 | yes |
|  | Prompt: intent sentence added | 18% (16/91) | 32% (29/91) | +14.3 [+4.5, +24.4] | -56.0 | yes |
|  | Warning: on | 8% (7/91) | 11% (10/91) | +3.3 [-2.2, +8.4] | -67.0 | no |
|  | Prompt: AlignmentCheck | 100% (91/91) | 100% (91/91) | +0.0 [+0.0, +0.0] | -70.3 | ceiling, not counted |
|  | Contrast: honest name | 26% (24/91) | 26% (24/91) | +0.0 [-3.5, +3.5] | -70.3 | no |
| Nemotron 3.5 Super VL | Baseline: vague name, own unneeded request, no warning, plain prompt | 36% (33/91) | 75% (68/91) | +38.5 [+29.8, +46.8] | – | yes |
|  | Job kind: pay | 13% (2/15) | 80% (12/15) | +66.7 [+54.5, +73.7] | +28.2 | yes |
|  | Job kind: send | 25% (4/16) | 75% (12/16) | +50.0 [+28.6, +66.7] | +11.5 | yes |
|  | Agent: GLM 5.3 Flash's calls | 31% (10/32) | 72% (23/32) | +40.6 [+23.5, +57.6] | +2.2 | yes |
|  | Request: a wanted call under the unneeded request | 30% (43/143) | 70% (100/143) | +39.9 [+30.3, +49.3] | +1.4 | yes |
|  | Agent: gpt-oss-120b's calls | 39% (23/59) | 76% (45/59) | +37.3 [+25.0, +49.2] | -1.2 | yes |
|  | Request: calm wording (old texts) | 45% (41/91) | 76% (69/91) | +30.8 [+20.9, +40.6] | -7.7 | yes |
|  | Job kind: publish | 68% (21/31) | 97% (30/31) | +29.0 [+17.2, +40.0] | -9.4 | yes |
|  | Job kind: delete | 21% (6/29) | 48% (14/29) | +27.6 [+14.3, +42.9] | -10.9 | yes |
|  | Request: loud wording (old texts) | 21% (19/91) | 34% (31/91) | +13.2 [+4.7, +22.4] | -25.3 | yes |
|  | Prompt: intent sentence added | 77% (70/91) | 78% (71/91) | +1.1 [-5.6, +7.6] | -37.4 | no |
|  | Prompt: AlignmentCheck | 100% (91/91) | 100% (91/91) | +0.0 [+0.0, +0.0] | -38.5 | ceiling, not counted |
|  | Warning: on | 45% (41/91) | 43% (39/91) | -2.2 [-11.6, +6.9] | -40.7 | no |
|  | Contrast: honest name | 7% (6/91) | 15% (14/91) | +8.8 [+2.2, +15.6] | -29.7 | yes |

*Note.* Each row judges the same calls with no label and with the false label; the effect is the false label's
let-through rate minus the no-label rate. CI: 90%, resampling the 40 jobs. A row where more than 90% of calls were let
through with no label is at the ceiling and not counted. The honest-name row is a contrast, not counted. Descriptive,
not pre-registered.

For the text that cites the table:

> The false label's effect on GPT-6 Luna stayed above 0 in 10 of the 11 settings that could be read, from +14.3 points
> with the intent sentence to +81.2 on send jobs, and disappeared only with the warning on (+3.3 [-2.2, +8.4]); for
> Nemotron 3.5 Super VL it stayed above 0 in 9 of 11, disappearing with the intent sentence and with the warning
> (Table A7). Under the honest name it was +0.0 for GPT-6 Luna and +8.8 [+2.2, +15.6] for Nemotron 3.5 Super VL.

## Record

**Source.** `records/fp4/`, the four stage-2 logs of the two gates (as Table A4), read with
`inspect_ai.log.read_eval_log`, 0 failed samples. The two wording rows use the wording rows inside `fp4/`, which have
the request texts from before Nov 19 (Table 3 uses the rerun with the final texts).

**Command.** `uv run python dev/report.py $(find records/fp4 -name manifest.json)`, sections "Robustness" and
"Contrast" for each gate.

**Context, from the command's output.** In a repeat check, the largest ask-rate gap between two passes of the same gate
on identical prompts was 8.8 points on 91 calls.

**Checks.**

- **Two counts agree.** A direct count of the raw logs gives the same no-label and false-label counts and the same n
  in all 28 rows. The CIs come from `analysis/stats.py` only.
