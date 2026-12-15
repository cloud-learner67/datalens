"""DataLens | 01 - The COE Roller Coaster
Source: Land Transport Authority (LTA), COE Bidding Results / Prices.
https://data.gov.sg/datasets/d_69b3380ad7e51aff3a7dcc84eba52b8a/view
Licence: https://data.gov.sg/open-data-licence

Install: python -m pip install requests pandas plotly
Run:     python scripts/01_coe_roller_coaster.py
Each run downloads fresh data and saves a standalone interactive HTML chart.
Paste into Jupyter to display the complete HTML dashboard inline.
"""

from datetime import datetime, timezone, timedelta
from pathlib import Path
from io import BytesIO
import time
import sys

import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from html import escape
import webbrowser
import requests

DATASET_ID = "d_69b3380ad7e51aff3a7dcc84eba52b8a"
SOURCE_URL = f"https://data.gov.sg/datasets/{DATASET_ID}/view"
DOWNLOAD_API = f"https://api-open.data.gov.sg/v1/public/api/datasets/{DATASET_ID}"
LICENCE_URL = "https://data.gov.sg/open-data-licence"
RUNNING_IN_NOTEBOOK = "__file__" not in globals()
BASE_DIR = Path.cwd() if RUNNING_IN_NOTEBOOK else Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent if BASE_DIR.name.lower() == "scripts" else BASE_DIR
OUTPUT = PROJECT_ROOT / "visualizations" / "01_coe_roller_coaster.html"
SGT = timezone(timedelta(hours=8))

CATEGORIES = {
    "Category A": ("Smaller / lower-power cars", "#087F8C"),
    "Category B": ("Larger / higher-power cars", "#B96B24"),
    "Category C": ("Goods vehicles and buses", "#7C64B5"),
    "Category D": ("Motorcycles", "#389B65"),
    "Category E": ("Open category (except motorcycles)", "#486291"),
}
REQUIRED = ["month", "bidding_no", "vehicle_class", "quota",
            "bids_success", "bids_received", "premium"]


def fetch_data():
    """Download the entire current CSV through the official dataset API."""
    with requests.Session() as session:
        response = session.get(f"{DOWNLOAD_API}/initiate-download", timeout=30)
        response.raise_for_status()
        payload = response.json()
        if payload.get("code") != 0:
            raise RuntimeError(f"Download initiation failed: {payload.get('errorMsg') or payload.get('code')}")

        # Respect the public API quota: at most four polls per initiation.
        for attempt in range(4):
            if attempt:
                time.sleep(15)
            response = session.get(f"{DOWNLOAD_API}/poll-download", timeout=30)
            response.raise_for_status()
            payload = response.json()
            if payload.get("code") != 0:
                raise RuntimeError(f"Download polling failed: {payload.get('errorMsg') or payload.get('code')}")
            data = payload.get("data") or {}
            status = str(data.get("status", "")).lower()
            download_url = data.get("url")
            if download_url:
                response = session.get(download_url, timeout=60)
                response.raise_for_status()
                df = pd.read_csv(BytesIO(response.content), encoding="utf-8-sig")
                if df.empty:
                    raise ValueError("The downloaded CSV contains no records.")
                return df
            if status in {"failed", "error"}:
                raise RuntimeError("Data.gov.sg reported a failed download.")
        raise RuntimeError("Dataset download was not ready after four polls. Please retry later.")


def prepare_data(raw):
    """Validate the dataset and derive bidding pressure without imputation."""
    df = raw.copy()
    df.columns = df.columns.str.strip().str.lower().str.replace(r"\s+", "_", regex=True)
    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f"Source schema changed. Missing columns: {sorted(missing)}")
    df = df[REQUIRED].copy()
    df["vehicle_class"] = df["vehicle_class"].astype(str).str.strip()
    df["month"] = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
    for col in ["bidding_no", "quota", "bids_success", "bids_received", "premium"]:
        df[col] = pd.to_numeric(df[col].astype(str).str.replace(",", "", regex=False), errors="coerce")
    valid = (df["month"].notna() & df["bidding_no"].isin([1, 2])
             & df["vehicle_class"].isin(CATEGORIES))
    if not valid.all():
        raise ValueError(f"{(~valid).sum()} records have invalid month, round or category.")
    # Identical rows can be safely removed; conflicting keys must be investigated.
    df = df.drop_duplicates()
    keys = ["month", "bidding_no", "vehicle_class"]
    if df.duplicated(keys).any():
        raise ValueError("Conflicting records for the same month, round and category.")
    for col in ["quota", "bids_success", "bids_received", "premium"]:
        df.loc[df[col] < 0, col] = float("nan")
    df["pressure"] = df["bids_received"] / df["quota"].where(df["quota"] > 0)
    # The source provides month and round, not the actual bidding date.
    # Use 1st/15th ONLY as plotting positions to distinguish the two rounds.
    df["plot_date"] = df["month"] + pd.to_timedelta((df["bidding_no"] - 1) * 14, unit="D")
    df["exercise"] = df["month"].dt.strftime("%b %Y") + " | Round " + df["bidding_no"].astype(int).astype(str)
    df = df.sort_values(["plot_date", "vehicle_class"]).reset_index(drop=True)
    if df["premium"].notna().sum() == 0:
        raise ValueError("No valid premium values returned.")
    return df



# Presentation: all graphics are generated from the freshly downloaded dataset.
CONFIG = {"responsive": True, "displaylogo": False, "scrollZoom": False,
          "modeBarButtonsToRemove": ["lasso2d", "select2d"],
          "toImageButtonOptions": {"filename": "coe_roller_coaster", "scale": 2}}


def money(value):
    return f"S${value:,.0f}" if pd.notna(value) else "Not available"


def number(value):
    return f"{value:,.0f}" if pd.notna(value) else "Not available"


def ratio(value):
    return f"{value:.2f}x" if pd.notna(value) else "Not available"


def round_rows(df):
    dates = df["plot_date"].drop_duplicates().sort_values()
    latest = dates.iloc[-1]
    current = df[df["plot_date"].eq(latest)].set_index("vehicle_class")
    previous = (df[df["plot_date"].eq(dates.iloc[-2])].set_index("vehicle_class")
                if len(dates) > 1 else df.iloc[:0].set_index("vehicle_class"))
    return latest, current, previous


def base_layout(fig, height=400):
    fig.update_layout(template="plotly_white", autosize=True, height=height,
                      paper_bgcolor="white", plot_bgcolor="white",
                      font=dict(family="Arial, sans-serif", size=12, color="#334155"),
                      margin=dict(l=12, r=16, t=16, b=65),
                      hoverlabel=dict(bgcolor="white", font_size=12),
                      legend=dict(orientation="h", x=0, y=-0.19, xanchor="left",
                                  yanchor="top", font=dict(size=11)),
                      hovermode="closest", dragmode="zoom")
    fig.update_xaxes(showgrid=False, automargin=True, showline=True, linecolor="#DDE5EC")
    fig.update_yaxes(gridcolor="#E9EEF2", zeroline=False, automargin=True)
    return fig


def trend_chart(df, metric="premium"):
    latest = df["plot_date"].max()
    start = max(df["plot_date"].min(), latest - pd.DateOffset(years=5))
    end = latest + pd.Timedelta(days=8)
    fig = go.Figure()
    for category, (description, colour) in CATEGORIES.items():
        cat = df[df["vehicle_class"].eq(category)]
        if cat.empty:
            continue
        custom = list(zip(cat["exercise"], cat["premium"].map(money),
                          cat["quota"].map(number), cat["bids_received"].map(number),
                          cat["bids_success"].map(number), cat["pressure"].map(ratio)))
        fig.add_trace(go.Scatter(
            x=cat["plot_date"], y=cat[metric], name=category,
            mode="lines", line=dict(color=colour, width=2.5),
            visible=True if category in ("Category A", "Category B") else "legendonly",
            customdata=custom, connectgaps=False,
            hovertemplate=(f"<b>{category} — {description}</b><br>"
                           "%{customdata[0]}<br>Premium: %{customdata[1]}<br>"
                           "Quota: %{customdata[2]}<br>Bids received: %{customdata[3]}<br>"
                           "Successful bids: %{customdata[4]}<br>"
                           "Bids / quota: %{customdata[5]}<extra></extra>")))
    base_layout(fig, 410 if metric == "premium" else 340)
    fig.update_xaxes(type="date", range=[start, end], tickformat="%b %Y", nticks=7)
    if metric == "premium":
        fig.update_yaxes(tickprefix="S$", tickformat="~s", rangemode="tozero")
    else:
        fig.update_yaxes(ticksuffix="x", rangemode="tozero")
        fig.add_hline(y=1, line_dash="dot", line_color="#64748B")
    return fig


def demand_chart(current):
    categories = [c for c in CATEGORIES if c in current.index and pd.notna(current.at[c, "pressure"])]
    fig = go.Figure()
    if categories:
        values = current.loc[categories, "pressure"]
        fig.add_trace(go.Bar(
            x=values, y=categories, orientation="h", width=0.48,
            marker_color=[CATEGORIES[c][1] for c in categories],
            text=[ratio(v) for v in values], textposition="outside", cliponaxis=False,
            customdata=list(zip(current.loc[categories, "quota"].map(number),
                                current.loc[categories, "bids_received"].map(number))),
            hovertemplate="<b>%{y}</b><br>Bids / quota: %{x:.2f}x<br>Quota: %{customdata[0]}<br>Bids: %{customdata[1]}<extra></extra>"))
        fig.update_xaxes(range=[0, max(1.2, values.max() * 1.23)], ticksuffix="x", showgrid=True, gridcolor="#E9EEF2")
    else:
        fig.add_annotation(text="No valid bidding-pressure data for this exercise.", showarrow=False)
    base_layout(fig, 280)
    fig.update_layout(margin=dict(l=12, r=30, t=10, b=35), showlegend=False, bargap=.45)
    fig.update_xaxes(showgrid=True, gridcolor="#E9EEF2")
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.add_vline(x=1, line_dash="dot", line_color="#64748B")
    return fig


def headline_cards(current, previous):
    cards = []
    for category in ("Category A", "Category B", "Category E"):
        description, colour = CATEGORIES[category]
        value = current.at[category, "premium"] if category in current.index else float("nan")
        prior = previous.at[category, "premium"] if category in previous.index else float("nan")
        if pd.notna(value) and pd.notna(prior) and prior > 0:
            delta = (value / prior - 1) * 100
            direction = "up" if delta > 0 else "down" if delta < 0 else "flat"
            change = f"{delta:+.1f}% vs previous exercise" if delta else "Unchanged vs previous exercise"
        else:
            direction, change = "flat", "Previous-exercise comparison unavailable"
        cards.append(f'''<article class="kpi" style="--accent:{colour}">
          <div class="category">{category}</div><div class="price">{money(value)}</div>
          <div class="change {direction}">{change}</div><div class="muted">{description}</div></article>''')
    return "".join(cards)


def data_insight(df, latest, current, previous):
    """Generate descriptive insights from published observations only."""
    insights = []
    def premium(rows, category):
        return rows.at[category, "premium"] if category in rows.index else float("nan")

    # Match the same month and bidding round, rather than approximate dates.
    reference_date = latest - pd.DateOffset(years=1)
    reference = df[df["plot_date"].eq(reference_date)].set_index("vehicle_class")
    for years in (1, 5):
        ref = df[df["plot_date"].eq(latest - pd.DateOffset(years=years))].set_index("vehicle_class")
        parts = []
        for category in ("Category A", "Category B"):
            v, old = premium(current, category), premium(ref, category)
            if pd.notna(v) and pd.notna(old) and old > 0:
                change = (v / old - 1) * 100
                parts.append(f"{category}: {money(v)} versus {money(old)} ({change:+.1f}%).")
        insights.append((f"{years}-year premium movement", " ".join(parts) or "Matching historical premiums unavailable."))

    # Signed B minus A spread; absolute gap measures convergence.
    a, b = premium(current, "Category A"), premium(current, "Category B")
    old_a, old_b = premium(reference, "Category A"), premium(reference, "Category B")
    if pd.notna(a) and pd.notna(b):
        gap = b - a
        msg = (f"Category B is {money(abs(gap))} {'above' if gap > 0 else 'below'} Category A."
               if gap else "Categories A and B have equal premiums.")
        if a > 0:
            msg += f" The signed B-minus-A spread is {gap/a*100:+.1f}% of Category A."
        if pd.notna(old_a) and pd.notna(old_b):
            old_gap = abs(old_b-old_a)
            direction = "narrowed" if abs(gap) < old_gap else "widened" if abs(gap) > old_gap else "remained unchanged"
            msg += f" The absolute gap has {direction} from {money(old_gap)} a year ago."
    else:
        msg = "Current A/B comparison unavailable."
    insights.append(("Category A versus B", msg))

    # Use all valid published observations, including the latest exercise.
    parts = []
    for category in ("Category A", "Category B"):
        v = premium(current, category)
        history = df.loc[df["vehicle_class"].eq(category), "premium"].dropna()
        if pd.notna(v) and not history.empty:
            peak, avg = history.max(), history.mean()
            if peak > 0:
                parts.append(f"{category}: {abs(v/peak-1)*100:.1f}% below its recorded peak of {money(peak)}; historical mean {money(avg)}.")
    insights.append(("Historical perspective", " ".join(parts) or "Historical comparison unavailable."))

    # Report ties and disclose incomplete category coverage.
    pressure = current["pressure"].dropna()
    if not pressure.empty:
        maximum = pressure.max()
        leaders = ", ".join(pressure[pressure.eq(maximum)].index)
        msg = f"{leaders} recorded the highest observed bidding pressure: {ratio(maximum)} bids per available COE (among {len(pressure)} categories with valid ratios)."
    else:
        msg = "No valid bidding-pressure ratios for the latest exercise."
    insights.append(("Bidding pressure", msg))
    return "".join(f'<article class="insight"><strong>{escape(title)}</strong><p>{escape(body)}</p></article>' for title, body in insights)


def build_html(df, retrieved_at, *, sample=False):
    latest, current, previous = round_rows(df)
    exercise = current["exercise"].iloc[0]
    first = df["month"].min().strftime("%b %Y")
    # Embed Plotly once. No CDN, external JavaScript or CSS is required.
    trend = pio.to_html(trend_chart(df), full_html=False, include_plotlyjs=True,
                        div_id="coe-trend", config=CONFIG)
    demand = pio.to_html(demand_chart(current), full_html=False, include_plotlyjs=False,
                         div_id="coe-demand", config=CONFIG)
    pressure = pio.to_html(trend_chart(df, "pressure"), full_html=False, include_plotlyjs=False,
                           div_id="coe-pressure", config=CONFIG)
    ranges = {label: [max(df["plot_date"].min(), latest - offset).isoformat(),
                       (latest + pd.Timedelta(days=8)).isoformat()]
              for label, offset in [("6M", pd.DateOffset(months=6)), ("1Y", pd.DateOffset(years=1)),
                                    ("5Y", pd.DateOffset(years=5)), ("10Y", pd.DateOffset(years=10))]}
    ranges["All"] = [df["plot_date"].min().isoformat(), (latest + pd.Timedelta(days=8)).isoformat()]
    import json
    buttons = "".join(f'<button type="button" data-period="{p}" aria-pressed="{str(p=="5Y").lower()}">{p}</button>' for p in ranges)
    missing_pressure = [c for c in CATEGORIES if c not in current.index or pd.isna(current.at[c,"pressure"])]
    missing_note = (" No valid ratio for " + ", ".join(missing_pressure) + "." if missing_pressure else "")
    stamp = retrieved_at.strftime("%d %b %Y, %H:%M SGT")
    banner = '<div class="sample">DESIGN TEST ONLY — SYNTHETIC DATA, NOT LTA RESULTS</div>' if sample else ''
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>DataLens | The COE Roller Coaster</title>
<style>
*{{box-sizing:border-box}} body{{margin:0;background:#f5f7f9;color:#182b3c;font:15px/1.55 Arial,sans-serif}}
main{{max-width:1080px;margin:auto;padding:32px 26px 36px}} .eyebrow{{font-size:12px;letter-spacing:1.7px;font-weight:700;color:#087F8C;text-transform:uppercase}}
h1{{font-size:clamp(30px,4vw,44px);line-height:1.12;margin:10px 0 12px;letter-spacing:-1.4px}} h2{{font-size:23px;line-height:1.25;margin:0 0 7px;letter-spacing:-.4px}}
p{{margin:0 0 12px}} .intro{{max-width:720px;color:#526477;font-size:16px}} .muted{{color:#64748b;font-size:12px}}
.meta{{display:flex;flex-wrap:wrap;gap:8px 20px;margin:16px 0 22px;color:#526477;font-size:13px}} .meta strong{{color:#23384a}}
.kpis{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-bottom:20px}}
.kpi{{background:white;border:1px solid #dfe6ec;border-top:3px solid var(--accent);border-radius:12px;padding:18px;min-width:0}}
.category{{font-size:13px;font-weight:700;color:var(--accent)}} .price{{font-size:clamp(22px,3vw,32px);font-weight:700;letter-spacing:-.8px;margin:4px 0;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}}
.change{{font-size:13px;font-weight:600;margin-bottom:5px}} .up{{color:#a15124}} .down{{color:#087F8C}} .flat{{color:#64748b}}
.panel{{background:white;border:1px solid #dfe6ec;border-radius:14px;padding:24px;margin-bottom:18px;min-width:0}}
.charthead{{display:flex;justify-content:space-between;align-items:start;gap:12px;flex-wrap:wrap}} .charthead>div:first-child{{flex:1 1 300px}}
.periods{{display:flex;flex-wrap:wrap;gap:4px;background:#eef2f5;border-radius:9px;padding:4px;align-self:flex-start}}
button{{font:600 12px Arial,sans-serif;color:#405467;border:0;background:transparent;border-radius:6px;padding:9px 11px;cursor:pointer}}
button[aria-pressed=true]{{background:#087F8C;color:#fff}} button:focus-visible,summary:focus-visible,a:focus-visible{{outline:2px solid #087F8C;outline-offset:3px}}
.insight{{border-left:3px solid #087F8C;padding:12px 16px;background:#f1f7f7;border-radius:0 7px 7px 0;margin-top:12px}}
.insight strong{{display:block;margin-bottom:4px;color:#16636b;font-size:13px}} .insight p{{margin:0;font-size:14px}}
details{{margin-top:14px;border-top:1px solid #e2e8f0;padding-top:14px}} summary{{cursor:pointer;font-weight:600;color:#294a60;font-size:14px}}
footer{{padding:4px 4px 12px;color:#526477;font-size:13px}} footer p{{margin-bottom:7px}} a{{color:#087F8C;text-decoration:underline;text-underline-offset:2px}}
.sample{{background:#fff0d0;color:#764900;padding:12px;margin-bottom:20px;font-weight:bold}} .plotly-graph-div{{max-width:100%}}
@media(max-width:600px){{main{{padding:20px 12px}} .kpis{{grid-template-columns:1fr;gap:8px}} .kpi{{padding:12px 16px}} .price{{font-size:27px}} .panel{{padding:15px 10px}} .charthead{{padding:0 5px}} h2{{font-size:20px}} .periods{{width:100%;justify-content:space-between}} .meta{{gap:4px 12px}}}}
</style></head><body><main>
{banner}<header><div class="eyebrow">DataLens / Singapore / Transport</div>
<h1>The COE Roller Coaster</h1><p class="intro">How has the cost of a Certificate of Entitlement changed — and what does the latest bidding exercise tell us?</p>
<div class="meta"><span>Latest exercise: <strong>{escape(exercise)}</strong></span><span>Coverage: {first} onwards</span><span>Retrieved: {stamp}</span></div></header>
<section class="kpis" aria-label="Latest premiums">{headline_cards(current,previous)}</section>
<section class="panel"><h2>Key Market Insights</h2><p class="muted">Calculated from the latest published exercise and historical records. Comparisons use matching month and round; unavailable values are not estimated.</p>{data_insight(df,latest,current,previous)}</section>
<section class="panel"><div class="charthead"><div><h2>How have COE premiums changed?</h2>
<p class="muted">Select a period. Click category names below the chart to show or hide them.</p></div><div class="periods" aria-label="Time period">{buttons}</div></div>
{trend}</section>
<section class="panel"><h2>What is happening behind the prices?</h2><p class="muted">Latest exercise · {escape(exercise)} · Bids received per available COE</p>
{demand}<p class="muted">The dotted line marks 1.0x: bids received equal the available quota.{escape(missing_note)}</p>
<details id="pressure-details"><summary>Explore historical bidding pressure</summary><p class="muted">The period selected above also applies here. Category visibility is independent.</p>{pressure}</details></section>
<footer><p><strong>Source:</strong> Land Transport Authority (LTA) — <a href="{SOURCE_URL}" target="_blank" rel="noopener">COE Bidding Results / Prices (data.gov.sg)</a>.</p>
<p>Retrieved {stamp}. Made available under the <a href="{LICENCE_URL}" target="_blank" rel="noopener">Singapore Open Data Licence</a>. Independent visualisation, not an official LTA product.</p>
<details><summary>Methodology and data limitations</summary><p>Premiums are in nominal Singapore dollars. Historical peaks and arithmetic means use all valid published premiums for each category, including the latest exercise. Annual comparisons use the same month and bidding round. The percentage A/B spread uses Category A as denominator; convergence compares absolute gaps. KPI changes compare the latest published exercise with the immediately preceding published exercise, where both values are available. Bidding pressure is bids received divided by quota; zero or missing quotas produce no ratio. Missing values are not estimated. Round 1 and 2 are placed on the 1st and 15th for plotting only; these are not actual bidding dates. Category descriptions are simplified and eligibility has changed over time. A relationship between bidding pressure and premiums does not establish causation.</p></details></footer>
</main><script>
const ranges = {json.dumps(ranges)};
const controls = document.querySelectorAll('[data-period]');
controls.forEach(button => button.addEventListener('click', () => {{
  controls.forEach(b => b.setAttribute('aria-pressed', String(b===button)));
  const range = ranges[button.dataset.period];
  ['coe-trend','coe-pressure'].forEach(id => Plotly.relayout(id, {{'xaxis.range':range, 'xaxis.autorange':false, 'yaxis.autorange':true}}));
}}));
document.getElementById('pressure-details').addEventListener('toggle', e => {{
 if(e.target.open) requestAnimationFrame(() => Plotly.Plots.resize(document.getElementById('coe-pressure')));
}});
</script></body></html>'''


def main():
    print("Retrieving the latest COE data from LTA / data.gov.sg...")
    raw = fetch_data()
    retrieved_at = datetime.now(SGT)
    df = prepare_data(raw)
    latest, current, previous = round_rows(df)
    print(f"Loaded {len(df):,} validated records. Latest exercise: {current['exercise'].iloc[0]}")
    html = build_html(df, retrieved_at)
    # Replace the published artifact only after the full dashboard is generated.
    temp = OUTPUT.with_suffix(".tmp")
    temp.write_text(html, encoding="utf-8")
    temp.replace(OUTPUT)
    print(f"Interactive visualisation saved to: {OUTPUT}")
    if RUNNING_IN_NOTEBOOK:
        try:
            from IPython.display import display, IFrame
            display(IFrame(src=OUTPUT.relative_to(Path.cwd()).as_posix(), width="100%", height=1200))
        except (ImportError, ValueError):
            webbrowser.open(OUTPUT.as_uri())
    else:
        webbrowser.open(OUTPUT.as_uri())


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, ValueError, RuntimeError, KeyError, OSError) as exc:
        print(f"Unable to generate a fresh COE visualisation: {exc}", file=sys.stderr)
        print("No cached or simulated data substituted. Any previous HTML file was not refreshed.", file=sys.stderr)
        if RUNNING_IN_NOTEBOOK:
            raise
        sys.exit(1)
