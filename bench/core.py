"""Host-side checks for the synthetic workloads. Use only with trusted programs locally."""
from __future__ import annotations

import json
import math
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable


ROOT = Path(__file__).resolve().parents[1]
LANG = {"relay": "ts", "plume": "cpp", "conflict": "cpp", "rotor": "py", "ledger": "py"}
MAX_BYTES = 4 * 1024 * 1024


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def number(x):
    value = float(x)
    if not math.isfinite(value):
        raise ValueError("non-finite number")
    return value


def decode(payload: bytes):
    return json.loads(payload.decode("utf-8"), object_pairs_hook=pairs,
                      parse_float=number, parse_constant=number)


def equivalent(expected: Any, got: Any) -> bool:
    if type(expected) is float:
        return type(got) in (float, int) and math.isclose(
            expected, got, rel_tol=1e-8, abs_tol=1e-8
        )
    if type(got) is not type(expected):
        return False
    if isinstance(expected, list):
        return len(expected) == len(got) and all(
            equivalent(a, b) for a, b in zip(expected, got)
        )
    if isinstance(expected, dict):
        return expected.keys() == got.keys() and all(
            equivalent(v, got[k]) for k, v in expected.items()
        )
    return expected == got


@dataclass(frozen=True)
class Case:
    name: str
    data: str
    expected: Any
    evaluate: Callable | None = None
    seconds: int = 5

    def check(self, output):
        if self.evaluate:
            return self.evaluate(self.expected, output)
        return float(equivalent(self.expected, output)), {}


def encoded(data):
    return json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n"


def load_checks(task):
    # No candidate module is imported into the judge.
    import importlib
    return importlib.import_module(f"tasks.{task}.checks")


def build(task: str, folder: Path, work: Path, extra=()):
    ext = LANG[task]
    for item in folder.iterdir():
        if item.is_symlink():
            raise ValueError("source symlink")
        if item.is_file() and item.suffix in (".cpp", ".hpp", ".ts", ".py"):
            shutil.copyfile(item, work / item.name)
    entry = work / f"main.{ext}"
    if not entry.exists():
        raise ValueError("missing entrypoint")
    if ext == "cpp":
        subprocess.run(["g++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-pedantic",
                        *extra, "main.cpp", "-o", "run"], cwd=work, timeout=45, check=True)
        return [str(work / "run")]
    if ext == "ts":
        return ["node", str(entry)]
    return [sys.executable, "-E", "-s", "-B", str(entry)]


def run_once(cmd: list[str], case: Case, work: Path):
    # A fresh current directory per case also prevents accidental SQLite reuse.
    # Limit how much stdout the verifier ever loads into memory.
    with tempfile.TemporaryDirectory(dir=work) as cwd, tempfile.TemporaryFile() as out:
        with subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.PIPE, stdout=out,
                              stderr=subprocess.DEVNULL, start_new_session=True,
                              env={"PATH": os.environ["PATH"], "HOME": cwd,
                                   "LC_ALL": "C", "TMPDIR": cwd}) as proc:
            try:
                proc.communicate(case.data.encode(), timeout=case.seconds)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
                return 0.0, {"reason": "deadline"}
            if proc.returncode:
                return 0.0, {"reason": f"exit {proc.returncode}"}
        out.seek(0)
        output = out.read(MAX_BYTES + 1)
        if len(output) > MAX_BYTES:
            return 0.0, {"reason": "output limit"}
        try:
            value = decode(output)
            return case.check(value)
        except (ValueError, OverflowError, RecursionError, TypeError, KeyError, IndexError):
            return 0.0, {"reason": "invalid output"}


def grade(task, source, cases):
    with tempfile.TemporaryDirectory(prefix="flightline-") as tmp:
        work = Path(tmp)
        try:
            cmd = build(task, source, work)
        except (ValueError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
            return {"score": 0.0, "error": "build", "cases": []}
        rows = []
        for case in cases:
            score, detail = run_once(cmd, case, work)
            if not 0 <= score <= 1:
                raise RuntimeError("invalid evaluator score")
            rows.append({"case": case.name, "score": score, **detail})
        if not rows or len(rows) != len({row["case"] for row in rows}):
            raise RuntimeError("empty or duplicate case names")
        return {"score": sum(r["score"] for r in rows) / len(rows), "cases": rows}
