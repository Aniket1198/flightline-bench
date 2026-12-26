import subprocess
import sys
import tempfile
import unittest

from bench.core import ROOT


PROBE = """
from concurrent.futures import ThreadPoolExecutor
import sys
import threading
sys.path.insert(0, sys.argv[1])
from store import connect, snapshot
from book import book

connect().close()
workers = 8
ready = threading.Barrier(workers, timeout=10)
def attempt(k):
    db = connect()
    try:
        ready.wait()
        return book(db, str(k), [[str(k), 0, "test", 0, 10]])
    finally:
        db.close()

with ThreadPoolExecutor(max_workers=workers) as pool:
    replies = list(pool.map(attempt, range(workers)))
assert sorted(replies) == ["busy"]*(workers-1) + ["ok"], replies
db = connect()
assert len(snapshot(db)) == 1
for k, reply in enumerate(replies):
    assert book(db, str(k), [[str(k), 0, "test", 0, 10]]) == reply
db.close()
"""


class Contention(unittest.TestCase):
    def test_one_writer_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "-I", "-c", PROBE,
                            ROOT/"tasks"/"ledger"/"solution"], cwd=tmp, check=True, timeout=20)
