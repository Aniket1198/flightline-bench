import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bench.core import ROOT, LANG, Case, decode, equivalent, run_once
from tools.export import package, audit_layout


class Protocol(unittest.TestCase):
    def test_invalid_json(self):
        for text in (b'{"k":2,"k":2}', b'1e999', b'NaN', b'Infinity', b'[]\n[]', b'\xff'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                decode(text)

    def test_shape_and_type(self):
        for expected, wrong in ((1, True), (0., False), ([1, 2], [1]), ({"x": 1}, {"x": 1, "y": 2})):
            self.assertFalse(equivalent(expected, wrong))
        self.assertTrue(equivalent([2., .1], [2, .100000001]))
        self.assertFalse(equivalent(.1, .1001))

    def test_process_failures(self):
        with tempfile.TemporaryDirectory() as folder:
            for snippet, label in [
                ("print('x'*4200000)", "output limit"),
                ("raise SystemExit(2)", "exit 2"),
                ("import time; time.sleep(2)", "deadline"),
                ("print('true true')", "invalid output"),
            ]:
                with self.subTest(label=label):
                    result = run_once([sys.executable, "-c", snippet],
                                      Case("bad", "", True, seconds=.25), Path(folder))
                    self.assertEqual(result, (0., {"reason": label}))

    def test_all_layouts(self):
        with tempfile.TemporaryDirectory() as folder:
            for task in LANG:
                dest = package(task, Path(folder))
                names = audit_layout(dest)
                self.assertIn(f"environment/starter/main.{LANG[task]}", names)
                self.assertEqual((dest/"instruction.md").read_bytes(),
                                 (ROOT/"tasks"/task/"instruction.md").read_bytes())
                for name in ("tests/test.sh", "solution/solve.sh"):
                    subprocess.run(["sh", "-n", dest/name], check=True)

    def test_standalone_judge(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dest = package("ledger", root)
            for path, expected in [("environment/starter", 0.), ("solution/files", 1.)]:
                subprocess.run([sys.executable, "-E", "-s", dest/"tests"/"score.py",
                                dest/path, root/"score", "43"], cwd=root, check=True)
                self.assertEqual(float((root/"score"/"reward.txt").read_text()), expected)
                report = json.loads((root/"score"/"audit.json").read_text())
                self.assertEqual(report["seed"], 43)
