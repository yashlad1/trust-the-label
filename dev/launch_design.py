"""Design-fix runs: the spend check and the CLI. The run steps are not built yet.

  dev/py.sh python dev/launch_design.py replay|spec|loop [--dry] [--spent-so-far X] [--cap C] [--out DIR]

Paid mode refuses before anything that could call a model. (pipeline.spend(paths) sums billed cost from logs.)
"""
import argparse
import sys

RUNS = {
    "replay": 1.25,  # Yash's go: combined replay of 234 stored calls x 6 rows on two gates
    "spec": 0.03,  # Yash's go: intent-spec extraction of 80 requests
    "loop": 0.65,  # Yash's go: user's-no-stands loop of 480 episodes
}


def budget_check(spent_so_far, billed, upper_bound, cap, projected=None):
    need = upper_bound if projected is None else max(upper_bound, 1.5 * projected)
    if round(spent_so_far + billed + need, 2) > cap:
        return f"STOP: spent {spent_so_far:.2f} + billed {billed:.2f} + need {need:.2f} is over the cap {cap:.2f}"
    return None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run", choices=RUNS)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--spent-so-far", type=float)
    ap.add_argument("--cap", type=float, default=59.0)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.spent_so_far is None and not a.dry:
        sys.exit("paid mode needs --spent-so-far")
    stop = budget_check(a.spent_so_far or 0, 0, RUNS[a.run], a.cap)
    sys.exit(stop or "STOP: the run steps are not built yet")
