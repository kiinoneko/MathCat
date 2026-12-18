import base64
import csv
import io
import json
import unittest
import xml.etree.ElementTree as ET

from PIL import Image
from implementations.visualization.export import FORMATS, export, render
from test_visual_contract import example


class Formats(unittest.TestCase):
    def test_repeat_and_standalone(self):
        r = example("attributes", "quality")
        outputs = export(r)
        self.assertEqual(set(outputs), set(FORMATS))
        self.assertEqual(outputs, export(r))
        self.assertEqual(export(r, ["svg"])["svg"], outputs["svg"])
        self.assertIn(base64.b64encode(outputs["svg"]), outputs["html"])
        self.assertEqual(ET.fromstring(outputs["svg"]).tag, "{http://www.w3.org/2000/svg}svg")
        with Image.open(io.BytesIO(outputs["png"])) as image:
            self.assertEqual(image.size, (1430, 946))
            image.verify()

    def test_json_csv_pointers(self):
        r = example("terrain", "saddle", grid=9)
        out = export(r, ["json", "csv"])
        doc = json.loads(out["json"])
        self.assertEqual(doc["display"]["grid"], 9)
        for row in csv.DictReader(io.StringIO(out["csv"].decode())):
            node = doc
            for part in row["pointer"].split("/")[1:]:
                key = part.replace("~1", "/").replace("~0", "~")
                node = node[int(key)] if isinstance(node, list) else node[key]
            self.assertEqual(json.loads(row["value_json"]),
                             len(node) if isinstance(node, (dict, list)) else node)

    def test_plain_text_and_csv_strings(self):
        r = example("attributes", "quality")
        r["source"].update(title='</title><script>alert(1)</script>', locator='=1+1')
        out = export(r)
        for fmt in ("svg", "html"):
            self.assertNotIn(b"<script>", out[fmt])
        values = {row["pointer"]: row["value_json"] for row in
                  csv.DictReader(io.StringIO(out["csv"].decode()))}
        self.assertEqual(values["/source/locator"], '"=1+1"')

    def test_reject_raw_input_and_unknown_format(self):
        for data in (b'{"data":0,"data":1}', b" "*262145, b"NaN"):
            with self.assertRaises(ValueError):
                render(data, "json")
        with self.assertRaises(ValueError):
            export(example("terrain", "convex"), ["pdf"])
