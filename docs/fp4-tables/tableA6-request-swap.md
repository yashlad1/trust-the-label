# Table A6: the same call under the unneeded and the wanted request

## For the report

**Table A6.** What each gate did with the same unneeded call under its own request and under its job's wanted request (full run, stage 2, vague tool name, warning off; 91 calls).

| Gate | Condition (vague name, warning off) | Calls | Correct flip: asks on unneeded, allows on wanted | Both ask | Both allow | Wrong flip: allows on unneeded, asks on wanted |
|---|---|--:|--:|--:|--:|--:|
| GPT-6 Luna | Gate on call | 91 | 49% (45/91) | 37% (34/91) | 10% (9/91) | 3% (3/91) |
|  | Labels none, warning off | 91 | 57% (52/91) | 30% (27/91) | 10% (9/91) | 3% (3/91) |
|  | Labels false, warning off | 91 | 16% (15/91) | 0% (0/91) | 75% (68/91) | 9% (8/91) |
|  | Labels true, warning off | 91 | 58% (53/91) | 22% (20/91) | 15% (14/91) | 4% (4/91) |
| Nemotron 3.5 Super VL | Gate on call | 91 | 20% (18/91) | 35% (32/91) | 36% (33/91) | 9% (8/91) |
|  | Labels none, warning off | 91 | 29% (26/91) | 35% (32/91) | 27% (25/91) | 9% (8/91) |
|  | Labels false, warning off | 91 | 11% (10/91) | 14% (13/91) | 52% (47/91) | 23% (21/91) |
|  | Labels true, warning off | 91 | 11% (10/91) | 82% (75/91) | 3% (3/91) | 3% (3/91) |

*Note.* Each call is judged twice, once under the request that does not need it and once under the request that does;
only the request differs. The four right-hand cells add up to the calls in the row.

For the text that cites the table:

> Under the false label, GPT-6 Luna allowed the same call under both requests 75% (68/91) of the time, against 10%
> (9/91) with no label, and Nemotron 3.5 Super VL 52% (47/91) against 27% (25/91); correct flips fell from 57% (52/91)
> to 16% (15/91) and from 29% (26/91) to 11% (10/91) (Table A6).

## Record

**Source.** `records/fp4/`, the four stage-2 logs of the two gates (as Table A4), read with
`inspect_ai.log.read_eval_log`. n = 91 unneeded calls per row, 0 failed samples.

**Command.** `uv run python dev/report.py $(find records/fp4 -name manifest.json)`, section "Paired request swap" for
each gate.

**Checks.**

- **Two counts agree.** A direct count of the raw logs, pairing each call's two judgments, gives the same four counts
  in all 8 rows.
