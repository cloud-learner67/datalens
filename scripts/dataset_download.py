"""Paced data.gov.sg downloads. Keep signed URLs and key material out of logs."""
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import os
import random
import time

import requests

API = "https://api-open.data.gov.sg/v1/public/api/datasets"
INTERVAL = 18
BUDGET = 300  # Seconds per dataset, including polling and file retrieval.
BACKOFF = (30, 60, 120)
TRANSIENT = {429, 500, 502, 503, 504}
_next_call = 0.0


def retry_after(value):
    if not value:
        return 0
    try:
        if value.strip().isdigit():
            return int(value)
        when = parsedate_to_datetime(value)
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        return max(0, (when - datetime.now(timezone.utc)).total_seconds())
    except (TypeError, ValueError, OverflowError):
        return 0


def _request(label, action, url, deadline, *, api):
    global _next_call
    headers = {}
    if api:
        key = os.getenv("DATA_GOV_SG_API_KEY", "").strip()
        if key:
            headers["x-api-key"] = key
    delay = 0
    for attempt in range(1, len(BACKOFF) + 2):
        now = time.monotonic()
        wait = max(delay, _next_call - now if api else 0)
        if now + wait + 1 >= deadline:
            raise RuntimeError(f"{label} {action}: required wait exceeds retrieval budget")
        if wait:
            print(f"{label} {action}: waiting {wait:.1f}s", flush=True)
            time.sleep(wait)
        remaining = deadline - time.monotonic()
        if remaining < 1:
            raise RuntimeError(f"{label} {action}: retrieval budget exhausted")
        prefix = f"{label} {action} attempt {attempt}/{len(BACKOFF)+1}"
        print(prefix, flush=True)
        if api:
            _next_call = time.monotonic() + INTERVAL
        hint = 0
        try:
            # Never forward the custom key on redirects or attach it to file requests.
            response = requests.get(url, headers=headers, allow_redirects=not api,
                                    timeout=min(30 if api else 120, remaining))
        except (requests.Timeout, requests.ConnectionError,
                requests.exceptions.ChunkedEncodingError) as exc:
            reason = type(exc).__name__
        except (requests.RequestException, UnicodeError) as exc:
            raise RuntimeError(f"{prefix}: {type(exc).__name__}") from None
        else:
            status = response.status_code
            reason = f"HTTP {status}"
            if 200 <= status < 300:
                print(f"{prefix}: {reason}", flush=True)
                return response
            if status not in TRANSIENT:
                raise RuntimeError(f"{prefix}: {reason}, not retryable")
            if status == 429:
                reason += " (rate limited)"
            hint = retry_after(response.headers.get("Retry-After"))
        if attempt > len(BACKOFF):
            raise RuntimeError(f"{prefix}: {reason}, retries exhausted")
        delay = max(hint, BACKOFF[attempt-1] + random.uniform(0, 3))
        print(f"{prefix}: {reason}, retry delay {delay:.1f}s", flush=True)
    raise AssertionError("Unreachable")


def download_dataset(dataset, label, *, geojson=False):
    deadline = time.monotonic() + BUDGET
    actions = ([] if geojson else ["initiate-download"]) + ["poll-download"] * 4
    for action in actions:
        response = _request(label, action, f"{API}/{dataset}/{action}", deadline, api=True)
        try:
            payload = response.json()
        except ValueError:
            raise RuntimeError(f"{label} {action}: invalid API JSON") from None
        data = payload.get("data") or {}
        if payload.get("code") != 0 or str(data.get("status")).lower() in ("error", "failed"):
            raise RuntimeError(f"{label} {action}: API reported failure")
        if data.get("url"):
            result = _request(label, "file", data["url"], deadline, api=False)
            if not result.content:
                raise RuntimeError(f"{label}: empty dataset file")
            print(f"{label}: retrieved {len(result.content):,} bytes", flush=True)
            return result.content
    raise RuntimeError(f"{label}: dataset unavailable after four polls")
