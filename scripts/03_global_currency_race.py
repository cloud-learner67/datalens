"""Build a self-contained ECB story from one fresh archive."""
import csv
import io
import json
import math
import re
import tempfile
import time
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path

from dataset_download import _request

ROOT = Path(__file__).resolve().parents[1]
URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
OUTPUT = ROOT / "visualizations/03_global_currency_race.html"


def parse(content):
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        member, = [n for n in archive.namelist() if n.endswith(".csv")]
        reader = csv.reader(io.StringIO(archive.read(member).decode("utf-8-sig")))
        header = next(reader)
        trailing = header[-1] == ""
        codes = header[1:-1] if trailing else header[1:]
        if (header[0] != "Date" or len(set(codes)) != len(codes)
                or "EUR" in codes or not all(re.fullmatch("[A-Z]{3}", c) for c in codes)):
            raise ValueError("Invalid ECB header")
        rows = {}
        today = datetime.now(timezone.utc).date()
        for row in reader:
            if len(row) != len(header) or (trailing and row[-1]):
                raise ValueError("Unexpected ECB columns")
            day = row[0]
            parsed = date.fromisoformat(day)
            if parsed.isoformat() != day or parsed > today or day in rows:
                raise ValueError(f"Invalid or duplicate date {day}")
            values = [None if v in ("", "N/A") else float(v) for v in row[1:1+len(codes)]]
            if any(v is not None and (not math.isfinite(v) or v <= 0) for v in values):
                raise ValueError(f"Invalid rate on {day}")
            rows[day] = [*values, 1]
    dates = sorted(rows)
    codes.append("EUR")
    if not dates or dates[0] != "1999-01-04":
        raise ValueError("Missing full ECB history")
    rates = {c: [rows[d][i] for d in dates] for i, c in enumerate(codes)}
    active = {c: series for c, series in rates.items() if series[-1] is not None}
    if not {"SGD", "USD", "JPY", "MYR", "CNY", "EUR"} <= active.keys():
        raise ValueError("Missing default currency on latest date")
    return dict(dates=dates, rates=active, inactive=sorted(rates.keys() - active.keys()))


def main():
    response = _request("ECB", "history", URL, time.monotonic() + 240, api=False)
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    data = parse(response.content)
    data["retrieved"] = stamp
    folder = ROOT / "scripts"
    html = (folder / "currency.html").read_text(encoding="utf8")
    for token, value in {
        "@@DATA@@": json.dumps(data, separators=(",", ":"), allow_nan=False),
        "@@MAP@@": (ROOT / "assets/currency-world.svg").read_text(encoding="utf8"),
        "@@JS@@": (folder / "currency.js").read_text(encoding="utf8"),
    }.items():
        if html.count(token) != 1 or not value.strip():
            raise ValueError(f"Missing story component {token}")
        html = html.replace(token, value)
    OUTPUT.parent.mkdir(exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=OUTPUT.parent, delete=False) as tmp:
        path = Path(tmp.name)
    try:
        path.write_text(html, encoding="utf8")
        path.replace(OUTPUT)
    finally:
        path.unlink(missing_ok=True)
    print(data["dates"][0], data["dates"][-1], len(data["dates"]), sorted(data["rates"]),
          data["inactive"], stamp, OUTPUT.stat().st_size)


if __name__ == "__main__":
    main()
