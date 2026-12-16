"""Isolated fixtures only. These tests never download or publish data."""
from pathlib import Path
import json
import runpy
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory

import pandas as pd

module = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/02_hdb_property_explorer.py"))
prepare, aggregate = module["prepare"], module["aggregate"]


class Explorer(unittest.TestCase):
    def setUp(self):
        self.end = pd.Period("2018-12")
        self.raw = pd.DataFrame([
            (str(month), "4 ROOM", "A", price, area)
            for month in pd.period_range("2017-01", "2017-12", freq="M")
            for price, area in [(100, 10), (100, 10), (200, 100)]
        ], columns=["month", "flat_type", "town", "resale_price", "floor_area_sqm"])
        for month in pd.period_range("2018-01", "2018-12", freq="M"):
            for price, area in [(110, 10), (110, 10), (220, 100), (330, 100)]:
                self.raw.loc[len(self.raw)] = [str(month), "4 ROOM", "A", price, area]

    def test_medians_growth_and_partial_month(self):
        self.raw.loc[len(self.raw)] = ["2019-01", "4 ROOM", "B", 900, 20]
        df, end = prepare(self.raw, self.end+1)
        self.assertEqual(end, self.end)
        data = aggregate(df, end)
        price, unit, growth, n, trend = data["series"]["4 ROOM"]["Singapore"]
        self.assertEqual((price, n), (165, 48))
        self.assertAlmostEqual(unit, 7.15)
        self.assertAlmostEqual(growth, 65)
        self.assertEqual(trend, [None]*4 + [165]*4)
        self.assertEqual(data["shares"]["4 ROOM"][1]["within"][0], 48)
        self.assertEqual(data["latest"], "2019-01")

    def test_bad_rows_and_schema(self):
        self.raw.loc[0, "month"] = "2018-13"
        self.raw.loc[3, "resale_price"] = 0
        self.raw.loc[6, "floor_area_sqm"] = -1
        self.assertEqual(len(prepare(self.raw, self.end+1)[0]), len(self.raw)-3)
        with self.assertRaises(ValueError):
            prepare(self.raw.drop(columns="town"), self.end+1)
        with self.assertRaises(ValueError):
            prepare(self.raw.iloc[3:], self.end+1)

    def test_unmatched(self):
        ring = [[103.8,1.3],[103.81,1.3],[103.81,1.31],[103.8,1.3]]
        source = dict(type="FeatureCollection", features=[
            dict(properties=dict(PLN_AREA_N=name), geometry=dict(type="Polygon",coordinates=[ring]))
            for name in ["OUTRAM", *map(str,range(54))]])
        result = module["geography"](source, ["CENTRAL AREA", "UNKNOWN"])
        self.assertEqual(result["unmatched"], ["UNKNOWN"])
        self.assertIn("CENTRAL AREA", result["points"])
        ring.pop()
        with self.assertRaises(ValueError):
            module["geography"](source, ["UNKNOWN"])

    def test_failure_preserves_output(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / "story.html"
            target.write_text("old")
            with patch.dict(module["main"].__globals__, OUTPUT=target, download=lambda _: b"invalid"):
                with self.assertRaises(json.JSONDecodeError):
                    module["main"]()
            self.assertEqual(target.read_text(), "old")
