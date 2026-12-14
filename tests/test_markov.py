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
