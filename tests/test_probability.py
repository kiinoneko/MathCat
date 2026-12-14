import unittest
from implementations.probability import probability


class ProbabilityTests(unittest.TestCase):
    def test_bayes(self):
        r = probability("bayes", prior=0.25, likelihood=1, false_positive=0.5)
        self.assertEqual(r, {"posterior": "2/5", "evidence": "5/8"})
        self.assertEqual(probability("conditional", joint=0.25, given=0.625)["conditional"],
                         r["posterior"])

    def test_population(self):
        r = probability("moments", x=[0, 2, 9], y=[4, 0, 5], weights=[1, 3, 0])
        self.assertEqual(r, dict(expectation=["3/2", "1"], variance=["3/4", "3"],
                                 std=["sqrt(3)/2", "sqrt(3)"], covariance="-3/2",
                                 correlation="-1"))
        self.assertEqual(probability("moments", x=[0, 2])["variance"], ["1"])
        self.assertIsNone(probability("moments", x=[1], y=[2])["correlation"])

    def test_invalid(self):
        for data in [dict(op="conditional", joint=0, given=0),
                     dict(op="conditional", joint=1, given=0.5),
                     dict(op="bayes", prior=1, likelihood=0, false_positive=1),
                     dict(op="bayes", prior=2, likelihood=1, false_positive=0),
                     dict(op="moments", x=[1], y=[2, 3]),
                     dict(op="moments", x=[1], weights=[0]),
                     dict(op="moments", x=[1], weights=[-1])]:
            with self.assertRaises(ValueError):
                probability(**data)
