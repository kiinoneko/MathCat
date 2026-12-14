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
