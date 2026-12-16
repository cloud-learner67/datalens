"""Run from the project root, including via %run in Jupyter."""
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
import time

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1] if "__file__" in globals() else Path.cwd()
OUTPUT = ROOT / "visualizations/02_hdb_property_explorer.html"
HDB = "d_8b84c4ee58e3cfc0ece0d773c8ca6abc"
URA = "d_2cc750190544007400b2cfd5d7f53209"
SGT = timezone(timedelta(hours=8))
MINIMUM = 10
PROXIES = {"CENTRAL AREA": "OUTRAM", "KALLANG/WHAMPOA": "KALLANG"}


def download(dataset):
    base = f"https://api-open.data.gov.sg/v1/public/api/datasets/{dataset}"
    with requests.Session() as session:
        for attempt in range(5):
            if attempt > 1:
                time.sleep(15)
            action = "poll-download" if attempt else "initiate-download"
            response = session.get(f"{base}/{action}", timeout=30)
            response.raise_for_status()
            payload = response.json()
            data = payload.get("data") or {}
            if payload.get("code") != 0 or str(data.get("status")).lower() in ("error", "failed"):
                raise RuntimeError(f"{dataset} {action} failed: {payload.get('errorMsg')}")
            if data.get("url"):
                try:
                    result = session.get(data["url"], timeout=120)
                    result.raise_for_status()
                    return result.content
                except requests.RequestException as error:
                    raise RuntimeError(f"{dataset} file download failed: {type(error).__name__}") from None
    raise TimeoutError(f"{dataset} unavailable after four polls")


def prepare(raw, now):
    fields = ["month", "flat_type", "town", "resale_price", "floor_area_sqm"]
    missing = set(fields) - set(raw.columns)
    if missing:
        raise ValueError(f"Missing HDB columns: {sorted(missing)}")
    df = raw[fields].copy()
    for key in ("town", "flat_type"):
        df[key] = df[key].astype("string").str.strip().str.upper().replace("", pd.NA)
    df.month = pd.to_datetime(df.month, format="%Y-%m", errors="coerce").dt.to_period("M")
    valid = df.month.between(pd.Period("2017-01"), now) & df.town.notna() & df.flat_type.notna()
    for key in fields[-2:]:
        df[key] = pd.to_numeric(df[key], errors="coerce")
        valid &= df[key].gt(0) & df[key].lt(float("inf"))
    print(f"HDB rows {len(raw)}, invalid excluded {(~valid).sum()}")
    df = df[valid].copy()
    if df.empty or "4 ROOM" not in df.flat_type.values:
        raise ValueError("Missing valid 4 ROOM transactions")
    end = min(now - 1, df.month.max())
    if end < pd.Period("2018-12") or len(pd.period_range("2017-01", end).difference(df.month)) > 0:
        raise ValueError("Incomplete monthly history from January 2017")
    df["unit"] = df.resale_price / df.floor_area_sqm
    return df, end


def aggregate(df, end):
    complete = df[df.month <= end].copy()
    complete["quarter"] = complete.month.dt.asfreq("Q")
    last = end.asfreq("Q") - int(end.month % 3 != 0)
    quarters = pd.period_range("2017Q1", last, freq="Q")
    budgets = list(range(200000, 1500001, 50000))
    shares = {}
    result = {}
    for flat, group in complete.groupby("flat_type"):
        rows = {}
        for name, part in [("Singapore", group), *group.groupby("town")]:
            current = part[part.month > end - 12]
            prior = part[part.month.between(end - 23, end - 12)]
            price = unit = growth = None
            if len(current) >= MINIMUM:
                price = float(current.resale_price.median())
                unit = float(current.unit.median())
                if len(prior) >= MINIMUM:
                    growth = (price / prior.resale_price.median() - 1) * 100
            stats = part.groupby("quarter").resale_price.agg(["median", "size"]).reindex(quarters)
            trend = [float(m) if n >= MINIMUM else None for m, n in stats.values]
            rows[name] = [price, unit, growth, len(current) or None, trend]
        result[flat] = rows
        shares[flat] = []
        for sample in (group[group.month.dt.year == 2017], group[group.month > end - 12]):
            prices = sample.resale_price.sort_values()
            shares[flat].append({
                "count": len(prices),
                "within": prices.searchsorted(budgets, side="right").tolist()
            })
    if result.get("4 ROOM", {}).get("Singapore", [None])[0] is None:
        raise ValueError("Insufficient national 4 ROOM data")
    return dict(series=result, budgets=budgets, shares=shares, quarters=list(map(str, quarters)), towns=sorted(df.town.unique()),
                latest=str(df.month.max()), period=f"{end-11} to {end}",
                prior=f"{end-23} to {end-12}", minimum=MINIMUM)


def interior(polygon):
    """Midpoint of the widest land interval on a central horizontal scan line."""
    ys = [p[1] for p in polygon[0]]
    y = (min(ys) + max(ys)) / 2
    xs = sorted(x + (y-a)*(u-x)/(b-a) for ring in polygon
                for (x, a), (u, b) in zip(ring, ring[1:]) if (a <= y < b or b <= y < a))
    left, right = max(zip(xs[::2], xs[1::2]), key=lambda pair: pair[1]-pair[0])
    return [(left+right)/2, y]


def geography(source, towns):
    if source.get("type") != "FeatureCollection":
        raise ValueError("Expected URA GeoJSON FeatureCollection")
    paths, centers = [], {}
    for feature in source["features"]:
        name = feature["properties"]["PLN_AREA_N"].strip().upper()
        geo = feature["geometry"]
        if not name or name in centers or geo["type"] not in ("Polygon", "MultiPolygon"):
            raise ValueError(f"Unexpected URA feature: {name}")
        polygons = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
        shapes = []
        for polygon in polygons:
            shape = []
            for ring in polygon:
                if len(ring) < 4 or ring[0] != ring[-1]:
                    raise ValueError(f"Invalid ring in {name}")
                points = []
                for lon, lat in ring:
                    if not (103.5 < lon < 104.2 and 1.1 < lat < 1.6):
                        raise ValueError(f"Unexpected coordinates in {name}")
                    point = (round((lon-103.58)*2000, 1), round((1.49-lat)*2000, 1))
                    if not points or point != points[-1]:
                        points.append(point)
                if len(points) >= 4:
                    shape.append(points)
                    paths.append("M" + " ".join(f"{x},{y}" for x, y in points) + "Z")
            if shape:
                shapes.append(shape)
        def area(shape):
            ring = shape[0]
            return abs(sum(x*b-u*a for (x,a),(u,b) in zip(ring,ring[1:])))
        centers[name] = interior(max(shapes, key=area))
    if len(centers) < 55:
        raise ValueError("Incomplete URA planning areas")
    mapped = {t: centers[PROXIES.get(t,t)] for t in towns if PROXIES.get(t,t) in centers}
    unknown = sorted(set(towns)-mapped.keys())
    print(f"URA areas {len(centers)}, mapped {len(mapped)}/{len(towns)}, unmatched {unknown}")
    if not mapped:
        raise ValueError("No matching town proxies")
    return dict(path="".join(paths), points=mapped, unmatched=unknown)


def main():
    raw = pd.read_csv(BytesIO(download(HDB)), encoding="utf-8-sig")
    source = json.loads(download(URA))
    stamp = datetime.now(SGT)
    df, end = prepare(raw, pd.Period(stamp.strftime("%Y-%m")))
    data = aggregate(df, end)
    data.update(geography(source, data["towns"]))
    data["stamp"] = stamp.strftime("%d %b %Y %H:%M SGT")
    template = (ROOT / "scripts/hdb.html").read_text(encoding="utf8")
    payload = json.dumps(data, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
    html = template.replace("@HDB@", HDB).replace("@URA@", URA).replace("@DATA@", payload)
    if not all(s in html for s in (payload, HDB, URA, "The Changing Face", "</html>", "render()")):
        raise ValueError("Incomplete HDB template")
    OUTPUT.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(dir=OUTPUT.parent, delete=False, suffix=".tmp") as file:
        tmp = Path(file.name)
    try:
        tmp.write_text(html, encoding="utf8")
        tmp.replace(OUTPUT)
    finally:
        tmp.unlink(missing_ok=True)
    print(OUTPUT, OUTPUT.stat().st_size, "bytes")
    if "ipykernel" in __import__("sys").modules:
        from IPython.display import IFrame, display
        display(IFrame(OUTPUT.relative_to(ROOT).as_posix(), width="100%", height=850))


if __name__ == "__main__":
    main()
