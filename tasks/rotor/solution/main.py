"""Train an eight-bit linear classifier from order-domain vibration features."""
from __future__ import annotations

import json
import math
import sys


def standardize(rows):
    columns = list(zip(*rows))
    centers = [sum(col) / len(col) for col in columns]
    scales = [max(1e-6, math.sqrt(sum((x - c)**2 for x in col) / len(col)))
              for col, c in zip(columns, centers)]
    return centers, scales, [
        [(x-c)/s for x, c, s in zip(row, centers, scales)] + [1.]
        for row in rows
    ]


def softmax(logits):
    largest = max(logits)
    exp = [math.exp(x - largest) for x in logits]
    return [x/sum(exp) for x in exp]


def train(features, labels):
    center, scale, batch = standardize(features)
    width = len(batch[0])
    weights = [[0.] * width for _ in range(3)]
    for epoch in range(64):
        gradients = [[0.] * width for _ in weights]
        for vector, label in zip(batch, labels):
            probs = softmax([sum(x*w for x, w in zip(vector, row)) for row in weights])
            for k, gradient in enumerate(gradients):
                error = probs[k] - int(label == k)
                for j, x in enumerate(vector):
                    gradient[j] += error * x
        rate = 0.8 / math.sqrt(1 + epoch*.04)
        for row, gradient in zip(weights, gradients):
            for j in range(width):
                regularizer = .002 * row[j] if j+1 < width else 0
                row[j] -= rate * (gradient[j] / len(batch) + regularizer)

    # Fold the feature transform into each affine row before per-channel quantisation.
    output = []
    for row in weights:
        slopes = [w/s for w, s in zip(row, scale)]
        bias = row[-1] - sum(c*w for c, w in zip(center, slopes))
        coefficients = slopes + [bias]
        step = max(abs(x) for x in coefficients) / 127 or 1.
        output.append({"q": [round(x/step) for x in coefficients], "scale": step})
    return output


if __name__ == "__main__":
    batch = json.load(sys.stdin)
    print(json.dumps(train(batch["x"], batch["y"]), allow_nan=False))
