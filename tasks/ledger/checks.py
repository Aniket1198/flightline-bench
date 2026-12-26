import random
from bench.core import Case, encoded

MUTANTS = {
    "closed-stop": [("store.py", "stop > ?", "stop >= ?")],
    "partial-write": [("book.py", 'db.execute("ROLLBACK TO batch")', 'pass')],
    "uncached-failure": [("book.py", 'db.execute("INSERT INTO receipts',
                          'if reply == "ok": db.execute("INSERT INTO receipts')],
    "ignore-payload": [("book.py", 'prior[1] if prior[0] == canonical else "collision"', 'prior[1]')],
}


def model(stream):
    table, seen, replies = {}, {}, []
    for request in stream:
        if request is None:
            continue
        key, batch = request
        if key in seen:
            old, answer = seen[key]
            replies.append(answer if old == batch else "collision")
            continue
        staged = table.copy()
        for asset, expected, bay, start, stop in batch:
            if staged.get(asset, [0])[0] != expected:
                status = "version"
                break
            if bay is not None and any(
                b == bay and other != asset and max(start, x) < min(stop, y)
                for other, (_, b, x, y) in staged.items()
            ):
                status = "busy"
                break
            staged[asset] = [expected + 1, bay, start, stop]
        else:
            status, table = "ok", staged
        seen[key] = batch, status
        replies.append(status)
    return {"replies": replies, "state": [[k, *v] for k, v in sorted(table.items())]}


def cases(seed):
    rng = random.Random(seed)
    for i in range(5):
        t = rng.randrange(50)
        first = ["a", [["A", 0, "east", t, t+5]]]
        fail = ["c", [["C", 0, "west", 0, 3], ["D", 0, "east", t+1, t+3]]]
        seq = [first, ["b", [["B", 0, "east", t+5, t+9]]], fail, None, first,
               ["a", [["A", 1, None, None, None]]],
               ["d", [["A", 1, None, None, None]]], fail,
               ["e", [["A", 2, "north", 8, 12]]],
               ["f", [["Z", 0, "north", 20, 30], ["A", 9, None, None, None]]]]
        for n in range(i*45):
            if n % 9 == 0:
                seq.extend([None, rng.choice(seq)])
            ops = []
            for _ in range(rng.randint(1, 3)):
                start = rng.randint(0, 10)
                slot = [rng.choice(("east", "west")), start, start + rng.randint(1, 4)]
                ops.append([rng.choice("ABCDEF"), rng.randrange(5),
                            *(slot if rng.random() > .2 else [None]*3)])
            seq.append([str(n), ops])
        yield Case(f"recovery-{i}", encoded(seq), model(seq))
