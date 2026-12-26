import random
from collections import defaultdict

from bench.core import Case, encoded

MUTANTS = {
    "accept-closed-edge": [("main.ts", "if (start + this.width <= this.frontier)",
                            "if (start + this.width < this.frontier)")],
    "last-writer-tie": [("main.ts", "rev <= prior.rev", "rev < prior.rev")],
    "zero-is-missing": [("main.ts", "value === null", "!value")],
}


def batch(events, width, delay):
    # Independent offline model: retain histories and reduce them in a second pass.
    maximum = -1
    histories = defaultdict(list)
    late = stale = 0
    for tail, time, version, value in events:
        bucket = time // width
        if (bucket + 1) * width + delay <= maximum:
            late += 1
        else:
            histories[bucket, tail, time].append((version, value))
        maximum = max(maximum, time)
    winners = defaultdict(list)
    for (bucket, tail, time), entries in histories.items():
        highest = -1
        chosen = None
        for version, value in entries:
            if version > highest:
                highest, chosen = version, value
            else:
                stale += 1
        if chosen is not None:
            winners[bucket, tail].append((time, chosen))
    rows = []
    for (index, tail), samples in sorted(winners.items()):
        values = [v for _, v in sorted(samples)]
        crossings = sum((a < 0) != (b < 0) for a, b in zip(values, values[1:]))
        rows.append([index * width, tail, len(values), sum(values), max(values),
                     values[-1], crossings])
    return dict(windows=rows, late=late, stale=stale)


def cases(seed):
    rng = random.Random(seed)
    for i, (width, delay) in enumerate([(10, 3), (7, 0), (4, 17), (31, 12), (128, 130)]):
        stream = [["Q", 1, 0, -4], ["Q", 1, 0, 99], ["Q", 2, 1, 0],
                  ["T", 3, 4, None], ["T", 3, 3, 0], ["A", width + delay, 0, 5],
                  ["Q", 2, 3, 45]]
        for t in range(width + delay + 1, width + delay + 600 + 180*i):
            ts = t - rng.randrange(delay + width + 1)
            stream.append([rng.choice("QATZ"), ts, rng.randrange(4),
                           rng.choice([None, 0, rng.randint(-15, 30)])])
        payload = dict(events=stream, width=width, delay=delay)
        yield Case(f"width-{width}", encoded(payload), batch(**payload))
