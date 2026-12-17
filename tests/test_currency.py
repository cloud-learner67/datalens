"""Synthetic ECB archive checks. No network calls."""
import importlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
fx = importlib.import_module("03_global_currency_race")

HEADER = "Date,SGD,JPY,USD,MYR,CNY,TRL,"
FIRST = "1999-01-04,2,100,1,3,N/A,10,"
END = "2020-01-03,2,120,1,3,4,N/A,"


def archive(*rows):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr("eurofxref-hist.csv", "\n".join(rows))
    return buffer.getvalue()


class CurrencyTests(unittest.TestCase):
    def test_missing_retired_and_reference(self):
        result = fx.parse(archive(HEADER, END, FIRST))
        self.assertEqual(result["dates"], ["1999-01-04", "2020-01-03"])
        self.assertEqual(result["rates"]["EUR"], [1, 1])
        self.assertEqual(result["rates"]["CNY"], [None, 4])
        self.assertEqual(result["inactive"], ["TRL"])
        self.assertNotIn("TRL", result["rates"])

    def test_bad_observations(self):
        for bad in [FIRST, END.replace("01-03", "02-31"), END[:-2],
                    *(END.replace("120", n) for n in ("0", "-1", "nan", "inf", "x"))]:
            with self.subTest(row=bad), self.assertRaises(ValueError):
                fx.parse(archive(HEADER, FIRST, bad, END.replace("2020", "2021")))

    def test_bad_headers(self):
        for bad in ("XY", "X1Z", "EUR", "USD"):
            with self.subTest(code=bad), self.assertRaises(ValueError):
                fx.parse(archive(HEADER.replace("TRL", bad), FIRST, END))

    def test_failed_build_preserves_output(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(fx, "_request") as get:
            output = Path(folder) / "story.html"
            output.write_bytes(b"previous")
            get.return_value.content = archive(HEADER, FIRST, FIRST)
            with patch.object(fx, "OUTPUT", output), self.assertRaises(ValueError):
                fx.main()
            self.assertEqual(output.read_bytes(), b"previous")
            get.assert_called_once()
            self.assertFalse(get.call_args.kwargs["api"])
