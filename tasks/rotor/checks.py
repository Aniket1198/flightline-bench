import math
import random
from bench.core import Case, encoded

MUTANTS = {
    "rotate-labels": [("main.py", "return output", "return output[1:] + output[:1]")],
    "flat-logits": [("main.py", '"scale": step', '"scale": step * 0.00001')],
    "one-epoch": [("main.py", "range(64)", "range(1)")],
}


def features(rng, fault, unit):
    # Synthetic accelerometer sampled uniformly in shaft angle.
    amplitude = [rng.uniform(.07, .32) for _ in range(4)]
    amplitude[fault] += rng.uniform(.70, 1.35)
    phase = [rng.uniform(0, math.tau) for _ in amplitude]
    angles = [math.tau * i / 48 for i in range(48)]
    signal = [
        unit * sum(a * math.cos((j+1)*x + phase[j]) for j, a in enumerate(amplitude))
        + rng.gauss(0, .21) for x in angles
    ]
    power = []
    for order in range(1, 5):
        real = sum(v*math.cos(order*x) for x, v in zip(angles, signal))
        imag = sum(v*math.sin(order*x) for x, v in zip(angles, signal))
        power.append((real**2 + imag**2) / (len(signal)**2))
    norm = math.sqrt(sum(s*s for s in signal)/len(signal))
    return [p/sum(power) for p in power] + [
        norm, max(map(abs, signal))/norm, sum(signal)/len(signal), rng.uniform(0, 1)
    ]


def dataset(rng, permutation, units, size):
    samples = [(features(rng, j % 3, rng.choice(units)), permutation[j % 3])
               for j in range(size)]
    rng.shuffle(samples)
    return {"x": [x for x, _ in samples], "y": [label for _, label in samples]}


def evaluate(test, model):
    if type(model) is not list or len(model) != 3:
        raise ValueError("expected three outputs")
    rows = []
    for entry in model:
        if type(entry) is not dict or set(entry) != {"q", "scale"}:
            raise ValueError("unexpected model fields")
        q, scale = entry["q"], entry["scale"]
        if type(scale) not in (float, int) or not 0 < scale <= 1:
            raise ValueError("invalid scale")
        if type(q) is not list or len(q) != 9 or not all(
                type(w) is int and -127 <= w <= 127 for w in q):
            raise ValueError("invalid quantisation")
        rows.append([w*scale for w in q])
    confusion = [[0]*3 for _ in range(3)]
    loss = 0
    for x, y in zip(test["x"], test["y"]):
        logits = [sum(v*w for v, w in zip(x + [1.], row)) for row in rows]
        best = max(range(3), key=logits.__getitem__)
        confusion[y][best] += 1
        offset = logits[best]
        loss += offset - logits[y] + math.log(sum(math.exp(v-offset) for v in logits))
    loss /= len(test["y"])
    macro = sum(
        2*confusion[k][k]/(sum(confusion[k])+sum(r[k] for r in confusion))
        for k in range(3)
    ) / 3
    quality = max(0., min(1., (macro - .60)/.35, (.60 - loss)/.50))
    return quality, {"macro_f1": round(macro, 6), "nll": round(loss, 6)}


def cases(seed):
    rng = random.Random(seed)
    for i in range(4):
        order = rng.sample(range(3), 3)
        train = dataset(rng, order, [.9, 1., 1.1], 150)
        test = dataset(rng, order, [.70, .82, 1.24, 1.4], 180)
        yield Case(f"rig-{i}", encoded(train), test, evaluate)
