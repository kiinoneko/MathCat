import unittest
from implementations.game import game


class Games(unittest.TestCase):
    def test_dilemma(self):
        r = game([[3, 0], [5, 1]], [[3, 5], [0, 1]])
        self.assertEqual(r["dominant_rows"], [1])
        self.assertEqual(r["pure_nash"], [[1, 1]])
        self.assertNotIn([1, 1], r["efficient"])
        self.assertEqual(len(game([[0, 0]], [[0, 0]])["pure_nash"]), 2)
        with self.assertRaises(ValueError):
            game([[1]], [[1], [1]])
