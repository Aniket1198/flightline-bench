"""Readable cell-centred reference for the discrete plume model."""
import json
import math
import sys


def integrate(payload):
    tokens = iter(payload.split())
    nx, ny, blocks = (int(next(tokens)) for _ in range(3))
    cells = nx * ny
    diffusivity = [float(next(tokens)) for _ in range(cells)]
    field = [float(next(tokens)) for _ in range(cells)]
    mass = []
    for _ in range(blocks):
        u, v, duration = (float(next(tokens)) for _ in range(3))
        source = int(next(tokens))
        rate = float(next(tokens))
        cfl = duration * (abs(u) + abs(v) + 4 * max(diffusivity)) / 0.8
        count = max(1, math.ceil(cfl))
        dt = duration / count
        for _ in range(count):
            new = field.copy()
            new[source] += rate * dt
            for k, d in enumerate(diffusivity):
                if d == 0:
                    continue
                y, x = divmod(k, nx)
                neighbors = [(y * nx + (x + 1) % nx, u),
                             (y * nx + (x - 1) % nx, -u),
                             (k - nx, -v), (k + nx, v)]
                for j, speed in neighbors:
                    if not 0 <= j < cells or diffusivity[j] == 0:
                        continue
                    mix = 2 * d * diffusivity[j] / (d + diffusivity[j])
                    upstream = field[k] if speed >= 0 else field[j]
                    outflow = speed * upstream + mix * (field[k] - field[j])
                    new[k] -= dt * outflow
            field = new
        mass.append(math.fsum(field))
    return {"mass": mass, "field": field}


if __name__ == "__main__":
    print(json.dumps(integrate(sys.stdin.read())))
