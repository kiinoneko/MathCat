import unittest
from implementations.sample import sample


class Samples(unittest.TestCase):
    def test_inference(self):
        r = sample([1, 3, 5], null_mean=3, confidence=0.95)
        self.assertEqual(r["variance"], "4")
        self.assertAlmostEqual(r["p_value"], 1)
        self.assertAlmostEqual(r["interval"][1], 3+4.30265273*2/3**0.5, places=6)
        self.assertFalse(r["reject"])
        self.assertEqual(sample([2, 2])["variance"], "0")

    def test_invalid(self):
        for x, level in [([1], .95), ([0, 0], .95), ([1, 2], 1)]:
            with self.assertRaises(ValueError):
                sample(x, null_mean=1, confidence=level)

    def test_regression(self):
        d = sample([1, 3, 4, 6], design=[[0, 0], [1, 0], [0, 1], [1, 1]])
        for a, b in zip(d["coefficients"], [1, 2, 3]):
            self.assertAlmostEqual(a, b)
        self.assertAlmostEqual(sum(d["leverage"]), 3)
        r = sample([1, 2, 4], design=[[0], [1], [2]])
        self.assertAlmostEqual(r["coefficients"][1], 1.5)
        self.assertAlmostEqual(sum(r["residuals"]), 0)
        with self.assertRaises(ValueError):
            sample([1, 2, 3], design=[[1], [1], [1]])
