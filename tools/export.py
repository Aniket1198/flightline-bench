"""Build self-contained Harbor-layout packages with distinct public and review material."""
import json
import shutil
import stat
import tomllib
from pathlib import Path

from bench.core import ROOT, LANG


def shell(path, body):
    path.write_text("#!/bin/sh\nset -eu\n" + body.strip() + "\n")
    path.chmod(0o755)


def copy_sources(origin, target):
    target.mkdir(parents=True, exist_ok=True)
    for f in origin.iterdir():
        if f.is_file() and f.suffix in {".cpp", ".ts", ".py", ".hpp"}:
            shutil.copyfile(f, target / f.name)


def package(task, target):
    root = ROOT / "tasks" / task
    dest = target / task
    env, tests, solution = (dest / key for key in ["environment", "tests", "solution"])
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(root / "instruction.md", dest / "instruction.md")
    (dest / "task.toml").write_text(f'''schema_version = "1.4"
[task]
name = "flightline/{task}"
[agent]
timeout_sec = 1800.0
[verifier]
timeout_sec = 120.0
[environment]
network_mode = "no-network"
workdir = "/app"
cpus = 2
memory_mb = 2048
storage_mb = 4096
''')
    copy_sources(root/"starter", env/"starter")
    docker = (ROOT/"Dockerfile").read_text().split("# Local audit image")[0]
    (env/"Dockerfile").write_text(docker + "\nWORKDIR /app\nCOPY starter/ /app/\n")
    copy_sources(root/"solution", solution/"files")
    shell(solution/"solve.sh", 'cp /solution/files/* /app/')
    (tests/"bench").mkdir(parents=True)
    for name in ["core.py", "__init__.py"]:
        shutil.copyfile(ROOT/"bench"/name, tests/"bench"/name)
    package_dir = tests/"tasks"/task
    package_dir.mkdir(parents=True)
    for d in [package_dir.parent, package_dir]:
        (d/"__init__.py").touch()
    shutil.copyfile(root/"checks.py", package_dir/"checks.py")
    if task == "plume":
        copy_sources(root/"starter", package_dir/"starter")
    (tests/"score.py").write_text(f"""from pathlib import Path
import json
import secrets
import sys
from bench.core import grade, load_checks
seed = int(sys.argv[3]) if len(sys.argv) > 3 else secrets.randbits(48)
result = grade("{task}", Path(sys.argv[1]), load_checks("{task}").cases(seed))
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
(out/"audit.json").write_text(json.dumps({{"seed": seed, **result}}, indent=2))
(out/"reward.txt").write_text(str(result["score"]) + "\\n")
""")
    shell(tests/"test.sh", """mkdir -p /logs/verifier
printf '0\\n' > /logs/verifier/reward.txt
python3 -E -s /tests/score.py /app /logs/verifier""")
    return dest


def audit_layout(dest):
    spec = tomllib.loads((dest/"task.toml").read_text())
    if spec["environment"]["network_mode"] != "no-network":
        raise ValueError("unexpected network policy")
    for entry in ("tests/test.sh", "solution/solve.sh"):
        if not (dest/entry).stat().st_mode & stat.S_IXUSR:
            raise ValueError(entry)
    contents = [p for p in (dest/"environment").rglob("*") if p.is_file()]
    if any("checks" in f.name or "solution" in f.parts for f in contents):
        raise ValueError("private material in starter")
    return [str(f.relative_to(dest)) for f in sorted(contents)]


def export_all():
    base = ROOT / "build"
    base.mkdir(exist_ok=True)
    for task in LANG:
        target = base / "harbor" / task
        if target.exists():
            shutil.rmtree(target)
        folder = package(task, base/"harbor")
        files = audit_layout(folder)
        # A separate solver distribution contains no tests, solutions or grades.
        public = base/"public"/task
        if public.exists():
            shutil.rmtree(public)
        shutil.copytree(folder/"environment", public)
        shutil.copyfile(folder/"instruction.md", public/"instruction.md")
        for kind in ("harbor", "public"):
            shutil.make_archive(str(base/f"{task}-{kind}"), "zip", base/kind, task)
        print(f"{task}: {len(files)} environment files")


if __name__ == "__main__":
    export_all()
