"""Local evidence collection. No network access or package downloads required."""
import argparse
import json
import secrets
import sys
import tempfile
from pathlib import Path

from .core import LANG, ROOT, grade, load_checks


def mutate(source, changes, target):
    for file in source.iterdir():
        if file.is_file():
            (target / file.name).write_bytes(file.read_bytes())
    for name, old, new in changes:
        path = target / name
        text = path.read_text()
        if text.count(old) != 1:
            raise RuntimeError(f"stale mutation: {name} {old}")
        path.write_text(text.replace(old, new))


def audit(task, seed):
    checks = load_checks(task)
    root = ROOT / "tasks" / task
    cases = list(checks.cases(seed))
    oracle = grade(task, root / "solution", cases)
    noop = grade(task, root / "starter", cases)
    mutants = {}
    for label, changes in checks.MUTANTS.items():
        with tempfile.TemporaryDirectory() as tmp:
            mutate(root / "solution", changes, Path(tmp))
            result = grade(task, Path(tmp), cases)
        # A compiler error or crash is not evidence of a useful semantic test.
        valid = bool(result["cases"]) and all("reason" not in r for r in result["cases"])
        mutants[label] = {
            "score": result["score"],
            "killed": valid and result["score"] < 1,
            "missed": [r["case"] for r in result["cases"] if r["score"] < 1],
        }
    ok = (oracle["score"] == 1 and noop["score"] == 0 and len(noop["cases"]) == len(cases)
          and all("reason" not in r for r in noop["cases"])
          and bool(mutants) and all(m["killed"] for m in mutants.values()))
    return {"passed": ok, "oracle": oracle, "noop": noop, "mutations": mutants}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=[*LANG, "all"])
    parser.add_argument("--seed", type=int, help="fresh random seed when omitted")
    parser.add_argument("--candidate", type=Path, help="grade this folder instead of auditing")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    seed = args.seed if args.seed is not None else secrets.randbits(48)
    if args.candidate:
        if args.task == "all":
            parser.error("choose one task when specifying a candidate")
        result = grade(args.task, args.candidate, load_checks(args.task).cases(seed))
        print(json.dumps({"seed": seed, **result}, indent=2))
        return int(result["score"] != 1)
    report = {"seed": seed, "tasks": {}}
    print(f"Replay seed {seed}", flush=True)
    for task in LANG if args.task == "all" else [args.task]:
        result = audit(task, seed)
        report["tasks"][task] = result
        killed = sum(m["killed"] for m in result["mutations"].values())
        print(f"{task:10} oracle {result['oracle']['score']:.3f}  "
              f"noop {result['noop']['score']:.3f}  "
              f"killed {killed}/{len(result['mutations'])}  "
              f"{'PASS' if result['passed'] else 'REVIEW'}", flush=True)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return int(not all(r["passed"] for r in report["tasks"].values()))


if __name__ == "__main__":
    sys.exit(main())
