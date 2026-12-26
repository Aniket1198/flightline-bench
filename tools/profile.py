"""Measure end-to-end latency, holding the compiler, geometry and output fixed."""
import argparse
import json
import platform
import shutil
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

from bench.core import ROOT, build, decode, equivalent
from tasks.conflict.checks import sparse


def compare(count, seed, repeats):
    src = ROOT / "tasks" / "conflict"
    data, expected = sparse(count, seed)
    payload = data.encode()
    results = {"quadratic": [], "sweep": []}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        executables = {}
        for variant, path in [("quadratic", src/"starter"/"quadratic.cpp"),
                              ("sweep", src/"solution"/"main.cpp")]:
            staging = folder / variant
            staging.mkdir()
            shutil.copy(path, staging/"main.cpp")
            build_dir = staging/"bin"
            build_dir.mkdir()
            executables[variant] = build("conflict", staging, build_dir)
        for i in range(repeats+1):
            order = list(results)
            if i % 2:
                order.reverse()
            for name in order:
                start = time.perf_counter_ns()
                reply = subprocess.check_output(executables[name], input=payload, timeout=60)
                elapsed = (time.perf_counter_ns() - start)/1e6
                if not equivalent(expected, decode(reply)):
                    raise RuntimeError(f"{name} disagrees with independent island oracle")
                if i:
                    results[name].append(round(elapsed, 3))
    medians = {k: statistics.median(v) for k, v in results.items()}
    return {"tracks": int(data.split(" ", 1)[0]), "pairs": len(expected),
            "trials_ms": results, "median_ms": medians,
            "speedup": round(medians["quadratic"] / medians["sweep"], 2)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=314159)
    parser.add_argument("--repeats", type=int, default=5)
    opts = parser.parse_args()
    if opts.repeats < 1:
        parser.error("a positive trial count is required")
    print(json.dumps({
        "seed": opts.seed, "architecture": platform.machine(),
        "compiler": subprocess.check_output(["g++", "--version"], text=True).splitlines()[0],
        "timing": "warmup discarded, alternating order, includes pipes and startup",
        "measurements": [compare(n, opts.seed, opts.repeats) for n in (900, 3600, 9000)]
    }, indent=2))
