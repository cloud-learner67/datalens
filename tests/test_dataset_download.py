"""Offline checks for the shared downloader and both command-line entry points."""
import contextlib
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
import io
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

import requests
from scripts import dataset_download as client

ROOT = Path(__file__).resolve().parents[1]
FILE = "https://files.example.invalid/data?signature=private-test-value"


def response(status=200, *, url=None, retry=None):
    obj = Mock(status_code=status, content=b"data",
               headers={"Retry-After": retry} if retry else {})
    obj.json.return_value = {"code": 0, "data": {"url": url}}
    return obj


class DownloadTests(unittest.TestCase):
    def setUp(self):
        self.clock = 1000
        self.waits = []
        self.output = io.StringIO()
        stack = contextlib.ExitStack()
        self.addCleanup(stack.close)
        stack.enter_context(contextlib.redirect_stdout(self.output))
        stack.enter_context(patch.dict(os.environ, DATA_GOV_SG_API_KEY=""))
        stack.enter_context(patch.object(client, "_next_call", 0))
        stack.enter_context(patch.object(client.time, "monotonic", lambda: self.clock))
        stack.enter_context(patch.object(client.time, "sleep", self.advance))
        stack.enter_context(patch.object(client.random, "uniform", return_value=1))
        self.get = stack.enter_context(patch.object(client.requests, "get"))

    def advance(self, seconds):
        self.waits.append(seconds)
        self.clock += seconds

    def fetch(self):
        return client.download_dataset("test", "HDB")

    def test_polling_and_pacing_between_datasets(self):
        self.get.side_effect = [response(), response(), response(url=FILE), response(),
                                response(url=FILE), response()]
        self.assertEqual(self.fetch(), b"data")
        self.assertEqual(client.download_dataset("areas", "URA", geojson=True), b"data")
        self.assertEqual(self.waits, [18, 18, 18])
        self.assertTrue(self.get.call_args_list[4].args[0].endswith("/poll-download"))
        for call in self.get.call_args_list:
            self.assertEqual(call.kwargs["headers"], {})

    def test_key_only_on_official_api_and_rate_limit(self):
        os.environ["DATA_GOV_SG_API_KEY"] = "dummy-key"
        self.get.side_effect = [response(429, retry="55"), response(url=FILE), response()]
        self.fetch()
        self.assertEqual(self.waits, [55])
        for call in self.get.call_args_list[:2]:
            self.assertEqual(call.kwargs["headers"], {"x-api-key": "dummy-key"})
            self.assertFalse(call.kwargs["allow_redirects"])
        self.assertEqual(self.get.call_args.kwargs["headers"], {})
        self.assertIn("rate limited", self.output.getvalue())
        self.assertNotIn("dummy-key", self.output.getvalue())
        self.assertNotIn(FILE, self.output.getvalue())

    def test_retry_http_date(self):
        date = format_datetime(datetime.now(timezone.utc)+timedelta(seconds=90), usegmt=True)
        self.get.side_effect = [response(503, retry=date), response(url=FILE), response()]
        self.fetch()
        self.assertAlmostEqual(self.waits[0], 90, delta=2)

    def test_temporary_errors_and_file_retry(self):
        self.get.side_effect = [requests.Timeout(), requests.ConnectionError(), response(502),
                                response(url=FILE), response(500), response()]
        self.fetch()
        self.assertEqual(self.waits, [31, 61, 121, 31])

    def test_exhaustion(self):
        self.get.return_value = response(504)
        with self.assertRaisesRegex(RuntimeError, "504.*exhausted"):
            self.fetch()
        self.assertEqual(self.get.call_count, 4)
        self.assertEqual(self.waits, [31, 61, 121])

    def test_no_premature_retry(self):
        self.get.return_value = response(429, retry="3600")
        with self.assertRaisesRegex(RuntimeError, "budget"):
            self.fetch()
        self.assertFalse(self.waits)
        self.assertEqual(self.get.call_count, 1)

    def test_nonretryable_and_redaction(self):
        self.get.side_effect = [response(url=FILE), response(403)]
        with self.assertRaisesRegex(RuntimeError, "403") as error:
            self.fetch()
        self.assertNotIn(FILE, str(error.exception)+self.output.getvalue())
        self.assertEqual(self.get.call_count, 2)

    def test_poll_limit(self):
        self.get.return_value = response()
        with self.assertRaisesRegex(RuntimeError, "four polls"):
            self.fetch()
        self.assertEqual(self.get.call_count, 5)


class ExitTests(unittest.TestCase):
    def test_generators_stop_on_permanent_failure(self):
        program = """
import requests, runpy, sys
from unittest.mock import Mock
requests.get = Mock(return_value=Mock(status_code=401))
runpy.run_path(sys.argv[1], run_name="__main__")
"""
        for name in ("01_coe_roller_coaster.py", "02_hdb_property_explorer.py"):
            with self.subTest(script=name):
                result = subprocess.run([sys.executable, "-c", program, "scripts/"+name],
                                        cwd=ROOT, text=True, capture_output=True, timeout=60)
                self.assertEqual(result.returncode, 1)
                self.assertIn("HTTP 401", result.stdout+result.stderr)
