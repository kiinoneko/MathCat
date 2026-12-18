import unittest
from dataclasses import replace
from fractions import Fraction

from implementations.pipeline.contracts import Port, ports
from implementations.pipeline.conversion import check_link, convert


class ConversionTests(unittest.TestCase):
    def setUp(self):
        self.dist = ports("markov", states=["A", "B"])[1]["distribution"]
        self.joint = ports("information", states=["A", "B"])[0]["joint"]
        self.rules = ["to_real", "column"]

    def test_probability_and_shape_round_trip(self):
        log = []
        matrix = convert(["1/2", "1/2"], self.dist, self.joint, self.rules, 0, log)
        self.assertEqual(matrix, [[0.5], [0.5]])
        self.assertEqual([x["rule"] for x in log], self.rules)
        self.assertFalse(any(x["loss"] for x in log))
        self.assertEqual(convert(matrix, self.joint, self.dist, ["vector", "to_rational"], 0, []),
                         ["1/2", "1/2"])

    def test_precision_is_measured_before_acceptance(self):
        log = []
        with self.assertRaisesRegex(ValueError, "tolerance"):
            convert(["1/3", "2/3"], self.dist, self.joint, self.rules, 0, log)
        self.assertTrue(log[0]["loss"])
        self.assertEqual(Fraction(log[0]["max_abs_error"]), Fraction(2, 3)-Fraction(2/3))
        self.assertEqual(convert(["1/3", "2/3"], self.dist, self.joint, self.rules, 1e-15, []),
                         [[1/3], [2/3]])

    def test_no_implicit_cast_or_reordering(self):
        for rules in ([], ["to_real"], ["column"], ["vector"], ["normalize"], ["to_real", "row"]):
            with self.assertRaises(ValueError):
                check_link(self.dist, self.joint, rules)
        with self.assertRaisesRegex(ValueError, "states"):
            check_link(self.dist, replace(self.joint, states=("B", "A")), self.rules)
        for values in ([None, "1"], ["nan", "1"], ["1/0", "0"], ["1", "-1"],
                       ["0", "0"], ["1/2+0", "1/2"], ["1/2", "1/2", "0"]):
            with self.assertRaises(ValueError):
                convert(values, self.dist, self.joint, self.rules, 0, [])

    def test_unit_whitelist_and_exact_factor(self):
        m, cm = Port(unit="m"), Port(unit="cm")
        log = []
        self.assertEqual(convert(2, m, cm, ["m_to_cm"], 0, log), 200)
        self.assertEqual(log[0]["factor"], "100")
        self.assertEqual(convert(100, cm, m, ["cm_to_m"], 0, []), 1)
        self.assertEqual(convert(0.25, Port(unit="s"), Port(unit="ms"), ["s_to_ms"], 0, []), 250)
        with self.assertRaisesRegex(ValueError, "unit"):
            convert(2, m, cm, [], 0, [])
        with self.assertRaises(ValueError):
            convert(2, m, Port(unit="s"), ["m_to_s"], 0, [])

    def test_overflow_underflow_and_unknown(self):
        q, r = Port("rational"), Port()
        for value in ("1" + "0"*400, "1/1" + "0"*400):
            with self.assertRaises((ValueError, OverflowError)):
                convert(value, q, r, ["to_real"], 1, [])
        for bad in (None, True, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                convert(bad, r, q, ["to_rational"], 0, [])
