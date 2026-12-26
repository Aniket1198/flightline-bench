import itertools
import math
import random

from bench.core import Case

MUTANTS = {
    "open-tangency": [("main.cpp", "if (disc < 0)", "if (disc <= 0)")],
    "drop-equal-box": [("main.cpp", "p->high[axis] < b.low[axis]", "p->high[axis] <= b.low[axis]")],
    "ignore-climb": [("main.cpp", "if (v[2] == 0)", "if (true)")],
}


def exact(a, b, horizon, radius, height):
    x, y, z, u, v, w = (p-q for p, q in zip(a, b))
    lo, hi = 0., float(horizon)
    if w:
        start, stop = sorted(((height-z)/w, (-height-z)/w))
        lo, hi = max(lo, start), min(hi, stop)
    elif abs(z) > height:
        return None
    aa = u*u + v*v
    bb = 2*(x*u + y*v)
    cc = x*x + y*y - radius*radius
    if aa:
        det = bb*bb - 4*aa*cc
        if det < 0:
            return None
        lo = max(lo, (-bb - math.sqrt(det))/(2*aa))
        hi = min(hi, (-bb + math.sqrt(det))/(2*aa))
    elif cc > 0:
        return None
    if lo <= hi:
        return float(lo), float(hi)


def payload(rows, horizon=20, radius=10, height=4):
    return f"{len(rows)} {horizon} {radius} {height}\n" + "".join(
        " ".join(map(str, row)) + "\n" for row in rows
    )


def sparse(count, seed):
    # Islands are at least 1000 units apart and never travel more than 40 units.
    # Ground truth requires only the one possible pair in each island.
    rng = random.Random(seed)
    tagged = []
    for i in range(count):
        origin = 1000 * i
        tagged.append((i, (origin, 0, 0, 0, 0, 0)))
        if i % 9 == 0:
            tagged.append((i, (origin + 30, rng.randrange(11), 0, -2, 0, 0)))
    rng.shuffle(tagged)
    first, answer = {}, []
    for j, (key, row) in enumerate(tagged):
        if key in first:
            i = first[key]
            hit = exact(tagged[i][1], row, 20, 10, 4)
            if hit:
                answer.append([i, j, *hit])
        first[key] = j
    return payload([row for _, row in tagged]), sorted(answer)


def cases(seed):
    rng = random.Random(seed)
    zero = (0, 0, 0, 0, 0, 0)
    groups = {
        "contact": [zero, (-20, 10, 0, 2, 0, 0), (10, 0, 0, 0, 0, 0)],
        "descent": [zero, (0, 0, 22, 0, 0, -1), (5, 5, 4, 0, 0, 0)],
        "endpoints": [zero, (50, 0, 4, -2, 0, 0), (-10, 0, 0, -1, 0, 0)],
    }
    for scale in (40, 125):
        groups[f"cloud-{scale}"] = [zero, zero] + [
            tuple(rng.randint(-limit, limit) for limit in (scale, scale, 20, 8, 8, 4))
            for _ in range(150)]
    for name, rows in groups.items():
        answer = []
        for i, j in itertools.combinations(range(len(rows)), 2):
            hit = exact(rows[i], rows[j], 20, 10, 4)
            if hit:
                answer.append([i, j, *hit])
        yield Case(name, payload(rows), answer)
    data, answer = sparse(54000, seed)
    yield Case("sixty-thousand", data, answer, seconds=6)
