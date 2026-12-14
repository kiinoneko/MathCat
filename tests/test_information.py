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

    def test_divergence(self):
        self.assertEqual(information([[.5, 0], [0, .5]])["mutual"], 1)
        self.assertEqual(information([[.25]*2]*2)["information_gain"], 0)
        self.assertEqual(information(op="kl", p=[1, 0], q=[.5, .5])["bits"], 1)
        self.assertIsNone(information(op="kl", p=[.5, .5], q=[1, 0])["bits"])
        with self.assertRaises(ValueError):
            information(op="kl", p=[1], q=[0, 1])
