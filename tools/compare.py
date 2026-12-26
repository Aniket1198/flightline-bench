"""Compare semantic gate outcomes on two executions of the same seed."""
import json
import sys
from pathlib import Path


def outcomes(report):
    result = {}
    for task, row in report["tasks"].items():
        result[task] = {
            "passed": row["passed"],
            "oracle": [(c["case"], c["score"]) for c in row["oracle"]["cases"]],
            "starter": [(c["case"], c["score"]) for c in row["noop"]["cases"]],
            "mutations": {k: (v["killed"], v["missed"]) for k, v in row["mutations"].items()},
        }
    return report["seed"], result


if __name__ == "__main__":
    previous, current = [outcomes(json.loads(Path(p).read_text())) for p in sys.argv[1:]]
    if previous != current:
        raise SystemExit("Seed, case outcome or mutation coverage changed")
    print("Matched the saved case outcomes and mutation coverage.")
