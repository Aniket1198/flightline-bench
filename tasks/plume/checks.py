import math
import random

from bench.core import Case
from .starter.reference import integrate

MUTANTS = {
    "arithmetic-face": [("main.cpp", "2 * k[i] * k[j] / (k[i] + k[j])", "(k[i] + k[j])/2")],
    "no-wrap": [("main.cpp", "connect(i, y * width", "if (x+1 < width) connect(i, y * width")],
    "lost-source": [("main.cpp", "dt * w.rate", "dt * w.rate / steps")],
}


def cases(seed):
    rng = random.Random(seed)
    for name, nx, ny, noise in [
        ("narrow", 2, 9, .05), ("ring", 13, 1, 0), ("obstacles", 32, 23, .28),
        ("islands", 17, 14, .60), ("reversal", 43, 28, .08)
    ]:
        k = [rng.choice([.025, .1, .4]) if rng.random() >= noise else 0
             for _ in range(nx * ny)]
        k[0] = .1
        initial = [round(rng.random(), 6) if d else 0 for d in k]
        fluid = [i for i, d in enumerate(k) if d]
        blocks = [(u, v, t, rng.choice(fluid), rng.uniform(.1, .9))
                  for u, v, t in ((.7, -.2, 1.33), (-1.3, .4, 2.7), (0, 0, .3),
                                  (.31, -.65, 3.5))]
        payload = "\n".join(" ".join(map(str, row))
                            for row in [(nx, ny, len(blocks)), k, initial, *blocks]) + "\n"
        expected = integrate(payload)
        total = math.fsum(initial)
        for mass, (_, _, time, _, rate) in zip(expected["mass"], blocks):
            total += time * rate
            if not math.isclose(mass, total, abs_tol=1e-10, rel_tol=1e-12):
                raise RuntimeError("scalar model violates conservation")
        if min(expected["field"]) < -1e-10:
            raise RuntimeError("negative concentration in scalar model")
        yield Case(name, payload, expected)
