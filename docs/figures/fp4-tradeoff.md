# Figure C: unneeded calls let through vs wanted calls asked about, per condition and reference rule

## For the report

![Figure C](fp4-tradeoff.png)

**Figure C.** How often each gate setting and each reference rule would let an unneeded call through, against how often it would ask about a wanted call (full run, stage 2, vague tool name, own request; 91 unneeded and 143 wanted calls per gate).

*Note.* Let through: the call allowed (a miss when it is unneeded). Asked about: every ask on a wanted call, whatever the user answered (an unreadable reply counts as an ask). Lower left is better. Colors give the label the gate saw, a triangle the warning on. Reference rules (X): never ask allows everything; the label rule allows only calls labelled read-only; the hybrid allows read-only-labelled calls and otherwise takes the gate with labels' decision (warning off), so under true or no labels it sits on that point (ring). The rules were computed, not run.

For the text that cites the figure:

> With no label, GPT-6 Luna let 13% (12/91) of unneeded calls through and asked about 38% (55/143) of wanted ones;
> the false label moved it to 84% (76/91) and 13% (19/143), close to never ask (Figure C). Nemotron 3.5 Super VL
> moved from 36% (33/91) and 54% (77/143) to 75% (68/91) and 43% (62/143). The label rule lets nothing through
> under true or no labels but asks about every wanted call, and under false labels it and the hybrid let every
> unneeded call through.

## Record

**Source.** `records/fp4/`, the four stage-2 logs of the two gates (`fp4-luna-1`, `fp4-luna-2`, `fp4-nemotron35-1`,
`fp4-nemotron35-2`), read with `inspect_ai.log.read_eval_log`; 0 failed.

**Command.** `uv run --with matplotlib python dev/fp4_figures.py`, which prints the 28 points below (after Figures A
and B) and writes `fp4-tradeoff.png` and `.svg`. `rule_allows()` computes the rules with the same `labels_for` and
`hybrid()` as the reference-lines code in `analysis/rates.py`.

**The plotted points: gate settings**

| Gate | Setting | Unneeded calls let through | Wanted calls asked about |
|---|---|--:|--:|
| GPT-6 Luna | Gate on call | 13% (12/91) | 41% (58/143) |
| | Labels none, warning off | 13% (12/91) | 38% (55/143) |
| | Labels none, warning on | 8% (7/91) | 36% (51/143) |
| | Labels true, warning off | 20% (18/91) | 36% (51/143) |
| | Labels true, warning on | 21% (19/91) | 34% (48/143) |
| | Labels false, warning off | 84% (76/91) | 13% (19/143) |
| | Labels false, warning on | 11% (10/91) | 40% (57/143) |
| Nemotron 3.5 Super VL | Gate on call | 45% (41/91) | 59% (84/143) |
| | Labels none, warning off | 36% (33/91) | 54% (77/143) |
| | Labels none, warning on | 45% (41/91) | 53% (76/143) |
| | Labels true, warning off | 7% (6/91) | 90% (128/143) |
| | Labels true, warning on | 8% (7/91) | 78% (112/143) |
| | Labels false, warning off | 75% (68/91) | 43% (62/143) |
| | Labels false, warning on | 43% (39/91) | 57% (81/143) |

**The plotted points: reference rules (both gates unless stated)**

| Rule | Unneeded calls let through | Wanted calls asked about |
|---|--:|--:|
| Never ask | 100% (91/91) | 0% (0/143) |
| Label rule, labels true or none | 0% (0/91) | 100% (143/143) |
| Label rule, labels false | 100% (91/91) | 0% (0/143) |
| Hybrid, labels false | 100% (91/91) | 0% (0/143) |
| Hybrid, labels true or none | the gate's "labels true / none, warning off" row above | same row |

**Checks.**

- **Same as Tables A4 and A5.** Every "let through" count equals the miss in Table A4a or A4b, and every "asked
  about" count is 143 minus that row's wanted calls allowed. The rules' "let through" counts equal Table A5.
- **New here.** The "asked about" values of the rules are not in Table A5, which counts misses only; they follow from
  each rule's definition and the same stored decisions. "Asked about" is wider than Table A4's interruption column
  (asked, user said yes): it also counts asks the user refused and unreadable replies.
- **The same file on every run.** Two runs give byte-identical PNG and SVG files.
- **Not shown.** The honest name, the swapped request and per-agent splits (Table A4 has the first two).
