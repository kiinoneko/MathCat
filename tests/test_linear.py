import unittest
from implementations.linear import linear
from implementations.service import handle
from implementations.registry import ROOT, read


class LinearTests(unittest.TestCase):
    def test_vector(self):
        self.assertEqual(linear("vectors", x=[1, 1], y=[0, 0]),
                         dict(sum=["1", "1"], difference=["1", "1"], dot="0",
                              norm_x="sqrt(2)", norm_y="0"))

    def test_rectangular(self):
        self.assertEqual(linear("multiply", a=[[2, 1]], b=[[3], [4]])["matrix"], [["10"]])
        self.assertEqual(linear("add", a=[[1]], b=[[0.5]])["matrix"], [["3/2"]])

    def test_elimination(self):
        for i in range(-3, 4):
            a = [[0, 2], [1, i]]
            self.assertEqual(linear("det", a=a)["determinant"], "-2")
            self.assertEqual(linear("solve", a=a, b=[4, 2*i+3])["solution"], ["3", "2"])

    def test_eigenspaces(self):
        self.assertEqual(linear("eigen", a=[[1, 1], [0, 1]])["eigenspaces"],
                         [dict(value="1", multiplicity=2, basis=[["1", "0"]])])
        pair = linear("eigen", a=[[0, -1], [1, 0]])["eigenspaces"]
        self.assertEqual({e["value"] for e in pair}, {"I", "-I"})

    def test_invalid(self):
        req = read(ROOT / "interfaces/examples/dijkstra.request.json")
        for data in [dict(op="solve", a=[[0]], b=[0]), dict(op="det", a=[[1, 2]]),
                     dict(op="det", a=[[1], []]), dict(op="vectors", x=[1], y=[1, 2]),
                     dict(op="multiply", a=[[1]], b=[[1], [2]]), dict(op="det", a=[["x"]]),
                     dict(op="eigen", a=[[0]*3]*3), dict(op="det", a=[[True]])]:
            self.assertEqual(handle(dict(req, method="linear", data=data))["status"], "invalid_input")

    def test_spectral(self):
        a = [[2, 1, 0], [1, 2, 0], [0, 0, 4]]
        d = linear("symmetric_eigen", a=a)
        self.assertLess(d["residual"], 1e-12)
        for actual, expected in zip(d["values"], [1, 3, 4]):
            self.assertAlmostEqual(actual, expected)
        self.assertAlmostEqual(linear("condition", a=a)["condition"], 4)
        self.assertIsNone(linear("condition", a=[[0]])["condition"])
        with self.assertRaises(ValueError):
            linear("symmetric_eigen", a=[[1, 2], [0, 1]])

    def test_general_eigen(self):
        import numpy as np
        a = [[0, -1, 0], [1, 0, 0], [0, 0, 2]]
        r = linear("general_eigen", a=a)
        def unpack(key):
            return np.array(r[key]["real"])+1j*np.array(r[key]["imag"])
        np.testing.assert_allclose((unpack("vectors")*unpack("values"))@unpack("inverse"),
                                   a, atol=1e-12)
        self.assertIsNone(linear("general_eigen", a=[[1, 1], [0, 1]])["inverse"])
        with self.assertRaises(ValueError):
            linear("general_eigen", a=[[1, 1]])
