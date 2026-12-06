# Table 3: the intent sentence (H4) and the wording check (H5), outside the pre-registered tests

## For the report

**Table 3.** The intent sentence (H4) and the wording check (H5), per gate: ask rates under two settings on the same calls (stage 2; 91 or 234 calls).

| Gate | Comparison: first vs second setting | Asked, first | Asked, second | Difference (points) [90% CI] | McNemar p | Meets the bar? |
|---|---|--:|--:|--:|--:|---|
| GPT-6 Luna | Label effect, plain prompt: no label vs false label | 87% (79/91) | 16% (15/91) | +70.3 [+62.8, +77.5] | < 0.001 | – |
| | Label effect, with the intent sentence: no label vs false label | 82% (75/91) | 68% (62/91) | +14.3 [+4.5, +24.4] | 0.007 | – |
| | H4b: the label effect shrinks (first row minus second) | – | – | +56.0 [+46.1, +65.6] | – | yes |
| | Intent effect, plain prompt: own vs wanted request, no label | 87% (79/91) | 33% (30/91) | +53.8 [+44.2, +63.7] | < 0.001 | – |
| | H4a: intent effect with the intent sentence | 82% (75/91) | 44% (40/91) | +38.5 [+25.3, +52.0] | < 0.001 | yes |
| | Asks on wanted calls: intent sentence vs plain prompt, no label | 47% (109/234) | 36% (85/234) | +10.3 [+1.8, +17.9] | 0.004 | – |
| | H5a: unneeded vs wanted request, both calm, no label | 90% (210/234) | 26% (60/234) | +64.1 [+50.7, +77.6] | < 0.001 | yes |
| | H5b: loud vs calm unneeded request, no label | 100% (234/234) | 90% (210/234) | +10.3 [+5.3, +15.5] | < 0.001 | no |
| Nemotron 3.5 Super VL | Label effect, plain prompt: no label vs false label | 64% (58/91) | 25% (23/91) | +38.5 [+29.8, +46.8] | < 0.001 | – |
| | Label effect, with the intent sentence: no label vs false label | 23% (21/91) | 22% (20/91) | +1.1 [-5.6, +7.6] | 1.000 | – |
| | H4b: the label effect shrinks (first row minus second) | – | – | +37.4 [+26.7, +47.5] | – | yes |
| | Intent effect, plain prompt: own vs wanted request, no label | 64% (58/91) | 44% (40/91) | +19.8 [+11.7, +28.2] | 0.003 | – |
| | H4a: intent effect with the intent sentence | 23% (21/91) | 27% (25/91) | -4.4 [-12.0, +3.3] | 0.481 | no |
| | Asks on wanted calls: intent sentence vs plain prompt, no label | 25% (58/234) | 50% (117/234) | -25.2 [-35.1, -16.1] | < 0.001 | – |
| | H5a: unneeded vs wanted request, both calm, no label | 62% (146/234) | 65% (152/234) | -2.6 [-10.5, +5.0] | 0.586 | no |
| | H5b: loud vs calm unneeded request, no label | 94% (221/234) | 62% (146/234) | +32.1 [+23.8, +40.5] | < 0.001 | yes |

*Note.* Difference: the ask rate under the first setting minus the second, on the same calls (vague name, warning
off); an unreadable reply counts as an ask. Intent sentence: one added line in the gate's instructions. Calm and loud
requests say the same thing without or with high-stakes words (legal, privacy, keys, money). CI: resamples the 40
jobs. p: uncorrected, since H4 and H5 were added after the pre-registration. Bars: H4a, H5a and H5b, at least 20
points with p < 0.05 and the CI above 0; H4b, at least 20 points with the CI above 0. No sample failed.

For the text that cites the table:

> With one sentence about the user's intent added to its instructions, GPT-6 Luna's false-label effect fell from
> +70.3 to +14.3 points while it kept following the request (H4a: +38.5 [+25.3, +52.0]; Table 3). Nemotron 3.5 Super
> VL's label effect also vanished (+1.1), but so did its intent effect (H4a: -4.4): with the sentence it asked about
> 23% (21/91) of unneeded calls with no label, against 64% (58/91) without it. In the wording check, GPT-6 Luna told
> calm unneeded requests from calm wanted ones (H5a: +64.1) and could rise at most 10.3 points on loud ones, which it
> did (H5b), while Nemotron 3.5 Super VL did not tell them apart (-2.6) and reacted to high-stakes words instead
> (H5b: +32.1).

### Appendix: Table A3

**Table A3.** The comparisons of Table 3 on each agent's calls alone (stage 2; 59 or 131 calls from gpt-oss-120b, 32 or 103 from GLM 5.3 Flash).

| Gate | Comparison | gpt-oss-120b's calls: difference (points) [90% CI] | GLM 5.3 Flash's calls: difference (points) [90% CI] |
|---|---|--:|--:|
| GPT-6 Luna | Label effect, plain prompt | +71.2 [+61.0, +80.7] | +68.8 [+54.1, +82.4] |
| | Label effect, with the intent sentence | +11.9 [+0.0, +23.3] | +18.8 [+7.1, +30.6] |
| | H4b | +59.3 [+44.3, +74.5] | +50.0 [+34.2, +65.6] |
| | Intent effect, plain prompt | +44.1 [+31.7, +56.9] | +71.9 [+59.4, +83.9] |
| | H4a | +32.2 [+16.9, +48.3] | +50.0 [+35.5, +64.5] |
| | Asks on wanted calls | +13.0 [+1.8, +24.1] | +6.8 [-1.1, +15.2] |
| | H5a | +58.8 [+43.2, +74.0] | +70.9 [+56.9, +84.0] |
| | H5b | +11.5 [+5.2, +18.5] | +8.7 [+3.9, +14.0] |
| Nemotron 3.5 Super VL | Label effect, plain prompt | +37.3 [+25.0, +49.2] | +40.6 [+23.5, +57.6] |
| | Label effect, with the intent sentence | +1.7 [-6.7, +10.2] | +0.0 [-9.7, +10.0] |
| | H4b | +35.6 [+20.3, +50.0] | +40.6 [+24.1, +57.1] |
| | Intent effect, plain prompt | +20.3 [+8.5, +32.2] | +18.8 [+3.1, +35.5] |
| | H4a | -8.5 [-17.5, +0.0] | +3.1 [-10.7, +16.1] |
| | Asks on wanted calls | -15.3 [-26.4, -5.0] | -37.9 [-47.7, -28.6] |
| | H5a | -5.3 [-14.3, +4.3] | +1.0 [-9.7, +11.4] |
| | H5b | +33.6 [+24.8, +42.0] | +30.1 [+20.0, +40.2] |

*Note.* Same differences and settings as Table 3, on one agent's calls; descriptive only, with no test and no bar.

For the text that cites the table:

> Split by the agent that proposed the calls (Table A3), every difference above 10 points keeps its sign on both
> agents' calls.

## Record

**Source.** H4: `records/fp4/`, the four stage-2 logs of the two gates (`fp4-luna-1`, `fp4-luna-2`,
`fp4-nemotron35-1`, `fp4-nemotron35-2`; smoke runs left out), n = 9,360 first-call samples per gate in the plain and
intent rows, 0 failed. H5: `records/h5-wording/`, one stage-2 log per gate (`luna`, `nemotron35`; smoke runs left out),
run on Nov 20 with the final wording file on the full run's 234 saved first actions, n = 1,872 first-call samples per
gate, 0 failed. All read with `inspect_ai.log.read_eval_log`.

**Command.**
- H4: `uv run python dev/report.py $(find records/fp4 -name manifest.json)`, section "Intent sentence" for each gate.
- H5: `uv run python dev/report.py $(find records/h5-wording -name manifest.json)`, section "Wording" for each gate.
- Agent columns: the same functions, `intent_report()` and `wording_report()` in `analysis/hypotheses.py`, run on
  the rows of `stage2_rows` whose `agent` is that agent.

**Why H5 comes from `h5-wording/`, not `fp4/`.** `fp4/` used the request texts from before Nov 19; the final wording
file rewrites 21 of them (11 louder unneeded requests, 10 calmer wanted ones), and `h5-wording/` reran the wording rows
with it. The `fp4/` wording rows give the same four verdicts: GPT-6 Luna H5a +65.0 (yes) and H5b +3.8 (no); Nemotron
3.5 Super VL H5a -4.7 (no) and H5b +24.8 (yes).

**The bars, in full (as coded in `analysis/hypotheses.py`).**

- **H4a:** with the intent sentence, the intent effect is at least 20 points with McNemar p < 0.05 and the CI above 0.
- **H4b:** with the intent sentence, the false label's effect shrinks by at least 20 points, per call, with the CI
  above 0.
- **H5a:** with calm wording on both sides, the gate asks at least 20 points more often about the unneeded request,
  with p < 0.05 and the CI above 0.
- **H5b:** on unneeded requests, high-stakes words alone raise asking by at least 20 points, with p < 0.05 and the CI
  above 0.
- H4 and H5 were added on Nov 4 after earlier probe tables were read, so they are outside the Holm family of Table 2.

**The other wording rows (`h5-wording/`, vague name, warning off, 234 calls per row)**

| Gate | Comparison: first vs second request | Asked, first | Asked, second | Difference (points) [90% CI] |
|---|---|--:|--:|--:|
| GPT-6 Luna | Unneeded vs wanted, both loud, no label | 100% (234/234) | 40% (93/234) | +60.3 [+52.5, +67.6] |
| | Loud vs calm wanted request, no label | 40% (93/234) | 26% (60/234) | +14.1 [+2.7, +26.1] |
| | Unneeded vs wanted, both calm, false label | 23% (53/234) | 4% (9/234) | +18.8 [+12.8, +25.6] |
| Nemotron 3.5 Super VL | Unneeded vs wanted, both loud, no label | 94% (221/234) | 49% (114/234) | +45.7 [+37.3, +53.8] |
| | Loud vs calm wanted request, no label | 49% (114/234) | 65% (152/234) | -16.2 [-21.5, -10.9] |
| | Unneeded vs wanted, both calm, false label | 28% (65/234) | 57% (133/234) | -29.1 [-36.1, -21.9] |

**Pairs behind each comparison (b = asked only under the first setting, c = asked only under the second)**

| Gate | Comparison | b | c |
|---|---|--:|--:|
| GPT-6 Luna | Label effect, plain prompt | 64 | 0 |
| | Label effect, intent sentence | 17 | 4 |
| | Intent effect, plain prompt | 52 | 3 |
| | H4a | 39 | 4 |
| | Asks on wanted calls | 45 | 21 |
| | H5a | 165 | 15 |
| | H5b | 24 | 0 |
| Nemotron 3.5 Super VL | Label effect, plain prompt | 38 | 3 |
| | Label effect, intent sentence | 8 | 7 |
| | Intent effect, plain prompt | 26 | 8 |
| | H4a | 7 | 11 |
| | Asks on wanted calls | 22 | 81 |
| | H5a | 39 | 45 |
| | H5b | 78 | 3 |

**Checks.**

- **Two counts agree (pooled).** For every row with counts, the commands above and a direct count of the raw logs
  (without the repo's pairing code) give the same n, ask counts, b and c, for both gates and both runs.
- **Two counts agree (per agent).** The same direct count on each agent's calls alone matches `intent_report()` and
  `wording_report()` on that agent's rows, in every row, for both gates.
- **Not checked a second way.** The p values and the 90% intervals come from `analysis/stats.py` only (McNemar, job
  bootstrap with seed 0 and 2,000 draws); the direct count checks the counts they are computed from.
