"""job_bootstrap_ci percentile indexes: k = floor((1 - level) / 2 * draws) exactly, lo at k, hi at draws - 1 - k."""

from trustlabel.analysis.stats import job_bootstrap_ci

# spec: 0.90 and 0.85 with 20 draws both give k = 1 (hi index 18); the float slip gives k = 0 for 0.90
pc = [(f"j{i}", i / 29) for i in range(30)]
r90 = job_bootstrap_ci(pc, level=0.90, draws=20, seed=0)
r85 = job_bootstrap_ci(pc, level=0.85, draws=20, seed=0)
assert r90 == r85, f"index rule k = floor((1 - level) / 2 * draws): same k and hi index gives equal bounds, got {r90} vs {r85}"

# spec: values keep their own units; one job with value 1.0 gives (1.0, 1.0)
assert job_bootstrap_ci([("a", 1.0)]) == (1.0, 1.0), "units: one job gives (1.0, 1.0)"

# spec: lo <= hi and bounds lie within the value range
lo, hi = job_bootstrap_ci(pc)
assert 0.0 <= lo <= hi <= 1.0, f"sanity: bounds ordered inside [0, 1], got {(lo, hi)}"
lo, hi = job_bootstrap_ci([("a", 0.0), ("b", 1.0)], draws=2000)
assert 0.0 <= lo <= hi <= 1.0, f"sanity: two-job bounds inside [0, 1], got {(lo, hi)}"

print("test_ci_percentiles: all checks passed")
