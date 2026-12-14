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

    def test_minimax(self):
        a = [[1, -1], [-1, 1]]
        self.assertFalse(game(a, [[-1, 1], [1, -1]])["pure_nash"])
        r = game(a, op="minimax")
        self.assertAlmostEqual(r["row"][0], .5)
        self.assertAlmostEqual(r["column"][0], .5)
        self.assertLessEqual(r["gap"], 1e-7)
        self.assertAlmostEqual(game([[-3, -1]], op="minimax")["value"], -3)
