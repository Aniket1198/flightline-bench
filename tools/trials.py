"""Summarize genuine per-attempt records. Do not treat reference runs as agent trials."""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from bench.core import LANG, decode


def review(rows, gates, minimum=5):
    attempts = set()
    grouped = {task: [] for task in LANG}
    for row in rows:
        task, trial, agent, decision, score = (
            row[k] for k in ("task", "trial", "agent", "audit", "score")
        )
        if not all(isinstance(s, str) and s.strip() for s in [agent, trial]):
            raise ValueError("missing agent or trial")
        if task not in LANG or (task, trial) in attempts:
            raise ValueError("unknown task or duplicate trial")
        if type(score) not in (int, float) or not 0 <= score <= 1:
            raise ValueError("bad score")
        if decision not in {"valid", "judge_bug", "shortcut", "infrastructure", "pending"}:
            raise ValueError("missing human disposition")
        attempts.add((task, trial))
        grouped[task].append(row)

    for task, batch in grouped.items():
        valid = [r["score"] for r in batch if r["audit"] == "valid"]
        observed = statistics.fmean(valid) if valid else None
        defects = sum(r["audit"] in {"judge_bug", "shortcut"} for r in batch)
        if not gates["tasks"][task]["passed"] or defects:
            verdict = "REPAIR"
        elif len(valid) < minimum or any(r["audit"] == "pending" for r in batch):
            verdict = "UNCLEAR"
        elif observed > .5:
            verdict = "REJECT"
        else:
            verdict = "REVIEW_FOR_SHIP"
        yield {"task": task, "valid": len(valid), "excluded": len(batch) - len(valid),
               "mean": observed, "defects": defects, "verdict": verdict}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("jsonl", type=Path, nargs="?")
    parser.add_argument("--gates", type=Path, default=Path("reports/gates.json"))
    args = parser.parse_args()
    records = ([decode(line) for line in args.jsonl.read_bytes().splitlines() if line.strip()]
               if args.jsonl else [])
    print(json.dumps(list(review(records, json.loads(args.gates.read_text()))), indent=2))
