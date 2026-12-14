import unittest
from implementations.markov import markov


class Chains(unittest.TestCase):
    def test_powers(self):
        p = [[.5, .5], [0, 1]]
        self.assertEqual(markov(p, [1, 0], 3)["distribution"], ["1/8", "7/8"])
        self.assertEqual(markov(p, [1, 0], 0)["distribution"], ["1", "0"])
        self.assertEqual(markov(p, [1, 0], 0)["absorbing"], [1])
        for bad in ([[1, 0]], [[.2]], [[2, -1], [0, 1]]):
            with self.assertRaises(ValueError):
                markov(bad, [1], 1)

    def test_stationary(self):
        def run(p):
            return markov(p, op="walk", start=0, seed=5, steps=3)
        r = run([[0, 1], [1, 0]])
        self.assertEqual(r["stationary"], [["1/2", "1/2"]])
        self.assertEqual(r["trajectory"], [0, 1, 0, 1])
        p = [[0, .5, .5], [0, 1, 0], [0, 0, 1]]
        self.assertEqual(run(p)["stationary"], [["0", "1", "0"], ["0", "0", "1"]])
        self.assertEqual(run(p), run(p))
        self.assertEqual(run([[.5, .5], [1, 0]])["stationary"], [["2/3", "1/3"]])
