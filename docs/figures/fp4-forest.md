# Figure B: every tested effect with its 90% interval, on all calls and per agent's calls

## For the report

![Figure B](fp4-forest.png)

**Figure B.** Every effect with a bar in Tables 2 and 3, with its 90% interval, for GPT-6 Luna (teal circles) and Nemotron 3.5 Super VL (purple diamonds), on all calls and on each agent's calls (stage 2; 91 or 234 calls in all, 59 or 131 from gpt-oss-120b, 32 or 103 from GLM 5.3 Flash).

*Note.* Effect: the difference in points defined for each test in Tables 2 and 3. Shaded: where the test's bar needs the result: the effect at least +20 (H1 metadata, H1c, H2a, H4a, H4b, H5a, H5b, which also need p < 0.05 or the CI above 0), the interval above 0 (H1 gap), inside ±10 (H1b, H3) or below +10 (H2b). Only the all-calls panel is a test; the agent panels are descriptive. H1 to H4 from the full run, H5 from the wording rerun. CI: resamples the 40 jobs.

For the text that cites the figure:

> Figure B puts every tested effect side by side. GPT-6 Luna meets every bar except H2b and H5b; Nemotron 3.5 Super
> VL misses H1b, H2b, H3, H4a and H5a. On each agent's calls alone the intervals widen, most on GLM 5.3
> Flash's 32 unneeded calls, but every effect above 10 points keeps its sign except GPT-6 Luna's H1 gap (+27.1 on
> gpt-oss-120b's calls, -3.1 on GLM 5.3 Flash's).

## Record

**Source.** H1 to H4: `records/fp4/`, the four stage-2 logs of the two gates (`fp4-luna-1`, `fp4-luna-2`,
`fp4-nemotron35-1`, `fp4-nemotron35-2`). H5: `records/h5-wording/`, one stage-2 log per gate (`luna`, `nemotron35`).
All read with `inspect_ai.log.read_eval_log`; 0 failed.

**Command.** `uv run --with matplotlib python dev/fp4_figures.py`, which prints the 66 plotted values (11 tests × 2
gates × 3 panels) after Figure A's four rows and writes `fp4-forest.png` and `.svg`. `forest()` computes each effect
with the specs and functions of `analysis/hypotheses.py` (`SPECS`, `effect_change`, `compare`, `paired`).

**Checks.**

- **Same as the tables.** All 66 printed values (effect and interval) appear on the table pages: the all-calls panel
  in Tables 2 and 3, the agent panels in Tables A1 and A2.
- **The same file on every run.** Two runs give byte-identical PNG and SVG files (the SVG is written without a date
  and with a fixed id salt).
- **Not shown.** H1 intent and the label-content row (no bar of their own) and the untested rows of Table 3. The
  verdicts read from Tables 2 and 3, not from the plot: the shading shows each bar's threshold, not its p condition.
- **Not checked a second way.** The intervals come from `analysis/stats.py` only, as in Tables 2 and 3.
