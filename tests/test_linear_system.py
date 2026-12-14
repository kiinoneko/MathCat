import unittest
from implementations.linear_system import linear_system


class Systems(unittest.TestCase):
    def test_singular(self):
        a = [[1, 2], [2, 4]]
        self.assertEqual(linear_system(a, [3, 6]), dict(
            rank=1, nullity=1, kernel=[["-2", "1"]], status="infinite", particular=["3", "0"]))
        self.assertEqual(linear_system(a, [1, 3])["status"], "inconsistent")
        self.assertEqual(linear_system([[0]], [0])["rank"], 0)

    def test_rectangular(self):
        self.assertEqual(linear_system([[2], [4]], [1, 2])["particular"], ["1/2"])
        self.assertEqual(linear_system([[0, 1, 0]], [2])["nullity"], 2)
        with self.assertRaises(ValueError):
            linear_system([[1]], [1, 2])
