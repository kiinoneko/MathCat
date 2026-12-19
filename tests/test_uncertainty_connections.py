from copy import deepcopy
from io import BytesIO
import unittest

from PIL import Image

from implementations.pipeline.history import digest
from implementations.registry import ROOT, read
from implementations.uncertainty.analysis import run
from implementations.uncertainty.scenarios import evolution, network
from implementations.visualization.uncertainty import intervals, png
from test_uncertainty_contract import study
from test_uncertainty_propagation import example


class Connections(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.job = read(ROOT/"models/uncertainty/scenarios.json")
        cls.results = run(cls.job)["scenarios"]

    def test_c(self):
        c = self.results["terrain"]
        self.assertEqual(c["points"]["probe"]["value_range"], [22,26])
        self.assertEqual(len(set(c["plans"])),2)

    def test_d(self):
        d = self.results["evolution"]["samples"]
        self.assertEqual(d[-1]["ranges"],[[1.33984375,2.0625],[-1,-1]])
        self.assertEqual(d[0]["baseline"], d[0]["alternative"])

    def test_e(self):
        for v in self.results["attributes"]["partitions"].values():
            self.assertAlmostEqual(v["agreement"],1/3)
            self.assertEqual(len(v["changed_pairs"]),4)

    def test_f(self):
        data = study([1,0,1,1], model="bernoulli",prior=dict(alpha=1,beta=1,reason="test"))
        data["propagation"] = example()
        r = run(data)
        self.assertEqual([i[0] for i in intervals(r)],["Confidence","Credible"])
        im = Image.open(BytesIO(png(r)))
        self.assertEqual(im.info["ResultSHA256"],digest(r))

    def test_g(self):
        g = self.results["network"]
        self.assertEqual(g["cases"],2)
        self.assertEqual(g["weak_component_range"],[2,3])
        self.assertEqual(g["centrality"]["c"]["betweenness"],["0","2/5"])

    def test_reject(self):
        alt = deepcopy(self.job["scenarios"]["evolution"])
        alt["alternative"]["time"]["steps"] = 2
        with self.assertRaises(ValueError):
            evolution(**alt)
        g = deepcopy(self.job["scenarios"]["network"])
        g["frames"][0]["edges"] = []
        with self.assertRaises(ValueError):
            network(g)
