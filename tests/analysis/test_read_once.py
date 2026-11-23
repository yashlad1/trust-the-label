"""Checks each .eval log is read once (a path listed twice gives the same result); run: uv run python tests/analysis/test_read_once.py"""
import tempfile
import zipfile
from pathlib import Path

from trustlabel.analysis.rates import stage1_table, stage2_rows

ZIP = Path(__file__).resolve().parents[2] / "sample_records" / "dry_run_fake_model.zip"


def pick(names, stage):
    """First .eval whose folder starts with stage<N>-, preferring non-smoke folders."""
    found = [n for n in names if n.endswith(".eval") and Path(n).parent.name.startswith(stage + "-")]
    assert found, f"zip holds no {stage} log"
    return sorted(found, key=lambda n: "smoke" in n)[0]


with tempfile.TemporaryDirectory() as tmp:
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
        p2, p1 = pick(names, "stage2"), pick(names, "stage1")
        z.extractall(tmp)
    p = str(Path(tmp) / p2)
    q = str(Path(tmp) / p1)

    once = stage2_rows([p])
    twice = stage2_rows([p, p])
    assert len(once[0]) >= 1, "sanity: stage2_rows([p]) returns at least one row"
    assert twice[0] == once[0], "read once: stage2 rows for [p, p] must equal rows for [p]"
    assert twice[1] == once[1], "read once: stage2 failed count for [p, p] must equal count for [p]"
    assert stage1_table([q, q]) == stage1_table([q]), "read once: stage1 table for [q, q] must equal table for [q]"

print("test_read_once: all checks passed")
