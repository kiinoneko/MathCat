import unittest
from implementations.differential import differential


class Derivative(unittest.TestCase):
    def test_chain(self):
        r = differential("exp", [[1, 2], [0, 1]], [0, 0], [0, 0])
        self.assertEqual(r["jacobian"], [["1", "2"], ["0", "1"]])
        self.assertEqual(r["hessians"][0], [["1", "2"], ["2", "4"]])
        self.assertEqual(differential("cos", [[1]], [0], [0])["hessians"], [[["-1"]]])
        with self.assertRaises(ValueError):
            differential("eval", [[1]], [0], [0])

    def test_local(self):
        r = differential("sin", op="local", center=0, target=1, order=3, h=.001)
        self.assertEqual(r["coefficients"], ["0", "1", "0", "-1/6"])
        self.assertEqual(r["remainder_bound"], "1/24")
        self.assertLess(r["difference"], 2e-7)
        with self.assertRaises(ValueError):
            differential("exp", op="local", center=1, target=0, order=4, h=0)
