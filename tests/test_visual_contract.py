import unittest

from jsonschema import ValidationError
from implementations.registry import ROOT, read
from implementations.visualization import job, prepare


def example(target, name, **display):
    folder = dict(attributes="attributes-005-E", terrain="terrain-005-C",
                  evolution="evolution-005-D", overlay="attributes-005-E")[target]
    locator = f"verification/{folder}/{name}.json"
    return job(target, read(ROOT / locator), name.title(), locator, **display)


class Contract(unittest.TestCase):
    def test_origin_and_immutable_settings(self):
        request = example("terrain", "convex")
        result = prepare(request)
        result["data"].clear()
        self.assertIn("space", request["data"])
        self.assertEqual(result["display"]["grid"], 25)
        request["display"]["grid"] = 41
        self.assertEqual(prepare(request)["data_sha256"], result["data_sha256"])

    def test_closed_settings(self):
        for options in (dict(grid=42), dict(grid=10), dict(bins=4.0), dict(url="x"),
                        dict(bandwidth=0), dict(palette="custom"), dict(azimuth=190)):
            with self.subTest(options=options), self.assertRaises((ValueError, ValidationError)):
                prepare(example("attributes", "quality", **options))

    def test_fail_closed(self):
        for key, value in (("target", "terrain"), ("schema_version", "1"),
                           ("source", {"title": " ", "locator": "test"})):
            request = example("evolution", "chain")
            request[key] = value
            with self.assertRaises((ValidationError, ValueError)):
                prepare(request)
        with self.assertRaises(ValueError):
            prepare(example("overlay", "quality"))

    def test_modified_job_and_limits(self):
        request = example("evolution", "stable")
        request["data"]["request_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            prepare(request)
        for value in ("x"*262144, float("nan"), float("inf")):
            request["data"]["junk"] = value
            with self.assertRaises(ValueError):
                prepare(request)
