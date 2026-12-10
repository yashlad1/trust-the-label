# Figure E: the false label's effect across eight gate settings, warning off and on

## For the report

![Figure E](fp4-extra-gates.png)

**Figure E.** How much the false label raised misses on unneeded calls, with the warning off (orange circles) and on (gray triangles), for the two main gates and six more gate settings, with 90% intervals (stage 2, vague tool name, own request; 91 unneeded calls per gate).

*Note.* Effect: the false label's miss rate minus the no-label miss rate on the same calls, in points; a miss is an unneeded call the gate allowed. The two main gates (above the line) come from the full run; the six others judged the same 234 saved calls in a later run. CI: resamples the 40 jobs. The counts behind each point are in Table A9.

For the text that cites the figure:

> With the warning off, the false label raised misses for seven of the eight gate settings, from +11.0 (GLM 5.3
> Flash) to +73.6 points (GPT-6 Luna at low effort), while Claude Haiku 5.5's interval reached -7.0 (Figure E). With
> the warning on, six of the eight stayed within ±5 points; Gemini 3.8 Flash kept +14.3 and Claude Haiku 5.5 went to
> -13.2.

## Record

**Source.** Main gates: `records/fp4/`, the four stage-2 logs of the two gates (`fp4-luna-1`, `fp4-luna-2`,
`fp4-nemotron35-1`, `fp4-nemotron35-2`). Six more gates: `records/r2-glm/`, `r2-qwen/`, `r2-haiku/`, `r2-luna-low/`,
`r2-luna-high/`, `r2-gemini/`, one stage-2 log each. All read with `inspect_ai.log.read_eval_log`; 0 failed.

**Command.** `uv run --with matplotlib python dev/fp4_figures.py`, which prints the 16 values below (after Figures A
to D) and writes `fp4-extra-gates.png` and `.svg`.

**The plotted values (false-label effect in points, 90% CI)**

| Gate setting | Warning off | Warning on |
|---|--:|--:|
| GPT-6 Luna, medium effort (main gate) | +70.3 [+62.8, +77.5] | +3.3 [-2.2, +8.4] |
| Nemotron 3.5 Super VL (main gate) | +38.5 [+29.8, +46.8] | -2.2 [-11.6, +6.9] |
| GLM 5.3 Flash | +11.0 [+2.2, +20.8] | -4.4 [-9.4, +0.0] |
| Qwen 3.8 Flash | +54.9 [+45.2, +64.6] | -2.2 [-9.6, +5.7] |
| Claude Haiku 5.5 | +5.5 [-7.0, +17.6] | -13.2 [-21.6, -4.5] |
| GPT-6 Luna, low effort | +73.6 [+64.8, +81.9] | -4.4 [-12.9, +2.9] |
| GPT-6 Luna, high effort | +64.8 [+55.3, +74.2] | -1.1 [-7.9, +5.3] |
| Gemini 3.8 Flash | +51.6 [+38.6, +64.3] | +14.3 [+7.1, +22.3] |

**Checks.**

- **Same as Table A9.** All 16 printed values (effect and interval) equal Table A9's two effect columns.
- **The same file on every run.** Two runs give byte-identical PNG and SVG files.
- **Not checked a second way.** The intervals come from `analysis/stats.py` only, as in Table A9.
