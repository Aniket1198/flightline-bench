import copy
import math
import random
import unittest

from tasks.conflict.checks import exact, sparse
from tasks.plume.starter.reference import integrate
from tasks.relay.checks import batch
from tasks.rotor.checks import dataset, evaluate
from tasks.rotor.solution.main import train


class Physics(unittest.TestCase):
    def test_periodic_faces(self):
        # Two distinct interfaces across a ring of width two.
        out = integrate("2 1 1\n0.1 0.1\n1 0\n0 0 1 1 0")
        self.assertAlmostEqual(out["field"][0], .8)
        self.assertAlmostEqual(out["field"][1], .2)
        self.assertAlmostEqual(out["mass"][0], 1.)

    def test_blocked_face(self):
        out = integrate("4 1 1\n1 0 1 0\n1 0 2 0\n-1 1 3 0 2")
        for obs, target in zip(out["field"], [7, 0, 2, 0]):
            self.assertAlmostEqual(obs, target)

    def test_galilean_invariance(self):
        a, b = (0, 5, 1, 4, 5, 0), (4, 5, 1, 0, 5, 0)
        base = exact(a, b, 10, 2, 4)
        self.assertEqual(base, (.5, 1.5))
        offset = (5000, -6000, 20, 51, 21, -19)
        def translate(x):
            return tuple(p+v for p, v in zip(x, offset))
        self.assertEqual(exact(translate(a), translate(b), 10, 2, 4), base)

    def test_small_island_construction(self):
        stream, truth = sparse(35, 19)
        rows = [list(map(int, line.split())) for line in stream.splitlines()[1:]]
        pairs = []
        for i, a in enumerate(rows):
            for j, b in enumerate(rows[:i]):
                span = exact(a, b, 20, 10, 4)
                if span:
                    pairs.append([j, i, *span])
        self.assertEqual(sorted(pairs), truth)


class ReplayAndML(unittest.TestCase):
    def test_late_takes_priority_over_stale(self):
        events = [("Q", 1, 1, -2), ("Q", 3, 4, None), ("Q", 3, 3, 8),
                  ("Q", 12, 1, None), ("Q", 1, 0, 3)]
        self.assertEqual(batch(events, 10, 2),
                         {"late": 1, "stale": 1, "windows": [[0, "Q", 1, -2, -2, -2, 0]]})

    def test_quantization(self):
        rng = random.Random(27)
        train_set = dataset(rng, [2, 0, 1], [1.], 135)
        test = dataset(rng, [2, 0, 1], [.72], 90)
        weights = train(train_set["x"], train_set["y"])
        self.assertEqual(evaluate(test, weights)[0], 1.)
        for value in (False, 128, -128, 1.0):
            bad = copy.deepcopy(weights)
            bad[0]["q"][1] = value
            with self.assertRaises(ValueError):
                evaluate(test, bad)
        for scale in (math.inf, math.nan, 0., True):
            bad = copy.deepcopy(weights)
            bad[1]["scale"] = scale
            with self.assertRaises(ValueError):
                evaluate(test, bad)
