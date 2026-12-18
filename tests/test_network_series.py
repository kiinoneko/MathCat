import unittest

from implementations.network.series import analyze
from test_network_contract import series


def paired(after, before=None, **meta):
    job = before or series()
    job["frames"].insert(0, dict(after["frames"][0], **meta))
    return analyze(job)["comparisons"][0]


class Series(unittest.TestCase):
    def test_change(self):
        c = paired(series("abce", ["ac","bc","ce"]), time=2)
        self.assertEqual(c["nodes_added"], ["e"])
        self.assertEqual(c["nodes_removed"], ["d"])
        self.assertEqual(c["edges"]["added"], [["a","c"]])
        self.assertEqual(c["edges"]["removed"], [["a","b"]])
        self.assertEqual(c["edges"]["scope"], [["c","e"]])
        self.assertEqual(c["jaccard"], "1/3")
        self.assertEqual(c["confirmed_delta"], 1)

    def test_uncertain(self):
        c = paired(series(pairs=["bc"], coverage="partial"), time=1)
        self.assertEqual(c["edges"]["removed"], [])
        self.assertEqual(c["edges"]["uncertain"], [["a","b"]])
        self.assertEqual(c["jaccard"], "1")

    def test_layer(self):
        job = series()
        job["frames"][0]["edges"][0].update(strength=5, cost=3)
        c = paired(job, layer="other")
        self.assertEqual(c["kind"], "layer")
        self.assertEqual([x["after"] for x in c["edges"]["weights"]], [3,5])
        self.assertEqual(paired(series(directed=True), layer="z")["status"], "direction_mismatch")

    def test_sequence(self):
        job = series()
        job["frames"] = [dict(job["frames"][0], time=t, layer=k)
                         for k in ["x", "y"] for t in [3, 0, 1]]
        out = analyze(job)
        self.assertEqual([c["kind"] for c in out["comparisons"]], ["time"]*4+["layer"]*3)
        self.assertEqual(out["comparisons"][1]["left"], ["x", 1])
        self.assertIsNone(paired(series(pairs=[]), series(pairs=[]), time=1)["jaccard"])
