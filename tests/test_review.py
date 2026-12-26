import unittest
from bench.core import LANG
from tools.trials import review


class TrialReview(unittest.TestCase):
    def setUp(self):
        self.gates = {"tasks": {key: {"passed": True} for key in LANG}}
        self.batch = [dict(task="relay", trial=str(i), agent="fixture", score=.4, audit="valid")
                      for i in range(5)]

    def verdict(self):
        return next(review(self.batch, self.gates))["verdict"]

    def test_insufficient_evidence(self):
        self.batch.pop()
        self.assertEqual(self.verdict(), "UNCLEAR")

    def test_bad_judge_overrides_score(self):
        self.batch[0]["audit"] = "judge_bug"
        self.assertEqual(self.verdict(), "REPAIR")

    def test_threshold(self):
        self.assertEqual(self.verdict(), "REVIEW_FOR_SHIP")
        self.batch[0]["score"] = 1.
        self.assertEqual(self.verdict(), "REJECT")

    def test_repeated_trial(self):
        self.batch.append(self.batch[0])
        with self.assertRaises(ValueError):
            self.verdict()
