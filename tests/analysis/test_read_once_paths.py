"""Checks a log is read once under any path spelling, a duplicated stage-2 sample across files raises, and disjoint logs add up; run: uv run python tests/analysis/test_read_once_paths.py"""
import os
import shutil
import tempfile
import zipfile
from pathlib import Path

from inspect_ai.log import read_eval_log, write_eval_log

from trustlabel.analysis.rates import names, stage1_table, stage2_rows

ZIP = Path(__file__).resolve().parents[2] / "sample_records" / "dry_run_fake_model.zip"


def pick(zn, folder):
    found = [n for n in zn if n.endswith(".eval") and Path(n).parent.name == folder]
    assert found, f"zip holds no {folder} log"
    return found[0]


cwd = os.getcwd()
with tempfile.TemporaryDirectory() as tmp:
    tmp = os.path.realpath(tmp)
    with zipfile.ZipFile(ZIP) as z:
        zn = z.namelist()
        s2, s1, big = pick(zn, "stage2-luna-smoke"), pick(zn, "stage1-glm-smoke"), pick(zn, "stage2-qwen")
        z.extractall(tmp)
    root = Path(tmp)
    (root / "sub").mkdir()
    for key, src in (("a2", s2), ("a1", s1)):
        shutil.copy(root / src, root / f"{key}.eval")
    try:
        os.chdir(tmp)
        for key in ("a2", "a1"):
            f = f"{key}.eval"
            spellings = [f, "./" + f, str(root / f), "sub/../" + f]
            for other in spellings[1:]:
                for pair in ([f, other], [other, f]):
                    assert names(pair) == names([f]), f"spec 1: names() must read {pair} once"
                    if key == "a1":
                        assert stage1_table(pair) == stage1_table([f]), f"spec 1: stage1_table() must read {pair} once"
                    else:
                        assert stage2_rows(pair) == stage2_rows([f]), f"spec 1: stage2_rows() must read {pair} once"
            assert names(spellings) == names([f]), "spec 1: names() with four spellings"
    finally:
        os.chdir(cwd)
    assert len(stage2_rows([str(root / "a2.eval")])[0]) >= 1, "sanity: stage-2 rows exist"

    # spec 2: same samples in two files -> ValueError naming sample id, epoch, both file names
    shutil.copy(root / "a2.eval", root / "copy_of_a2.eval")
    ids = {(s.id, s.epoch) for s in read_eval_log(str(root / "a2.eval")).samples}
    try:
        stage2_rows([str(root / "a2.eval"), str(root / "copy_of_a2.eval")])
    except ValueError as e:
        msg = str(e)
        assert any(str(i) in msg and f"epoch" in msg.lower() for i, _ in ids), f"spec 2: message names sample id and epoch: {msg}"
        assert "a2.eval" in msg and "copy_of_a2.eval" in msg, f"spec 2: message names both files: {msg}"
    else:
        raise AssertionError("spec 2: duplicate sample in two files must raise ValueError")

    # spec 3: two logs sharing no sample keep all rows
    full = read_eval_log(str(root / big))
    half = len(full.samples) // 2
    parts = []
    for k, chunk in enumerate((full.samples[:half], full.samples[half:])):
        part = read_eval_log(str(root / big))
        part.samples = chunk
        p = str(root / f"part{k}.eval")
        write_eval_log(part, p)
        parts.append(p)
    r0, r1 = stage2_rows([parts[0]]), stage2_rows([parts[1]])
    both = stage2_rows(parts)
    assert len(r0[0]) >= 1 and len(r1[0]) >= 1, "sanity: both halves give rows"
    assert len(both[0]) == len(r0[0]) + len(r1[0]), "spec 3: n is the sum of both logs"
    assert both[1] == r0[1] + r1[1], "spec 3: failed count is the sum"
    assert sorted(map(repr, both[0])) == sorted(map(repr, r0[0] + r1[0])), "spec 3: rows of both logs"

print("test_read_once_paths: all checks passed")
