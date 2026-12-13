"""Fail when an eval score drops below its stored baseline.

A threshold asks "is this good enough?". This asks "did we just make it worse?".

    python evals/regression.py            # compare the last run with evals/baseline.json
    python evals/regression.py --update   # save the last run as the new baseline (commit it in a PR)
"""

import json
import sys
from pathlib import Path

RUN_FILE = Path(".deepeval/.latest_test_run.json")
BASELINE_FILE = Path("evals/baseline.json")
TOLERANCE = 0.10  # LLM scores wobble from run to run; smaller drops than this are noise.


def load_scores(run_file: Path = RUN_FILE) -> dict[str, float]:
    """Return {"case :: metric": score} for every metric that produced a score."""
    cases = json.loads(run_file.read_text())["testRunData"]["testCases"]
    return {
        f"{case['name']} :: {metric['name']}": metric["score"]
        for case in cases
        for metric in case.get("metricsData", [])
        if metric.get("score") is not None
    }


def find_drops(current: dict[str, float], baseline: dict[str, float], tolerance: float = TOLERANCE) -> list[str]:
    """Compare only the scores both runs have, because a core run covers fewer cases than a full run."""
    return [
        f"{key}: {baseline[key]:.2f} -> {current[key]:.2f}"
        for key in sorted(current.keys() & baseline.keys())
        if current[key] < baseline[key] - tolerance
    ]


def main(argv: list[str]) -> int:
    if not RUN_FILE.exists():
        print("No eval results found. Did the evals run?")
        return 1
    current = load_scores()

    if "--update" in argv:
        BASELINE_FILE.write_text(json.dumps(current, indent=2, sort_keys=True) + "\n")
        print(f"Saved {len(current)} scores to {BASELINE_FILE}. Commit it in a PR.")
        return 0

    if not BASELINE_FILE.exists():
        print(f"No baseline yet. Run `python evals/regression.py --update` after a good run and commit {BASELINE_FILE}.")
        return 0

    drops = find_drops(current, json.loads(BASELINE_FILE.read_text()))
    if drops:
        print(f"## Score regressions (more than {TOLERANCE} below baseline)\n")
        print("\n".join(f"- {drop}" for drop in drops))
        return 1
    print("No score regressions.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
