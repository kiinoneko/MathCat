import unittest
from implementations.information import information


class Information(unittest.TestCase):
    def test_chain(self):
        r = information([[.25, .25], [.25, .25], [0, 0]])
        self.assertEqual(r["joint"], 2)
        self.assertEqual(r["x_given_y"], 1)
        self.assertEqual(information([[1]])["x"], 0)
        for p in ([[.5]], [[-1, 2]], [[True]]):
            with self.assertRaises(ValueError):
                information(p)
