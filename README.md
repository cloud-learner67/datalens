# DataLens

**See the world differently through data.**

DataLens is an independent public-data intelligence and storytelling initiative exploring Data Architecture, Data Engineering, Analytics and AI-assisted engineering. It transforms authoritative public datasets into interactive stories using a lightweight, reproducible architecture.

- [Live website](https://cloud-learner67.github.io/datalens/)
- [The COE Roller Coaster](https://cloud-learner67.github.io/datalens/stories/coe-roller-coaster.html)

> The sophistication should be in the insights, not the infrastructure.

## Current capabilities

The first live story explores Singapore's Certificate of Entitlement (COE) bidding results from January 2010 onwards. It provides:

- Latest premiums and changes from the preceding published bidding exercise.
- Interactive historical premium and bidding-pressure charts with period and category controls.
- Dynamically calculated one-year and five-year premium movements, Category A/B price gaps, historical peak and average comparisons, and bidding-pressure insights.
- Source attribution, retrieval timestamps and transparent methodology.

[The Changing Face of HDB Property Prices](stories/hdb-property-explorer.html) compares HDB towns on an offline SVG map, ranks towns, and tracks quarterly medians. Budget Time Machine compares the national share of sales at or below a selected price in 2017 and the latest complete twelve months. Five stories remain planned.

[The Global Currency Race](stories/global-currency-race.html) compares exchange rates using the [ECB historical archive](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip). Try a historical conversion, compare current currency areas or explore one monthly series in three views. DataLens calculates all cross rates and indices independently. See [ECB reuse terms](https://www.ecb.europa.eu/services/using-our-site/disclaimer/html/index.en.html).

The [HDB registration data](https://data.gov.sg/datasets/d_8b84c4ee58e3cfc0ece0d773c8ca6abc/view) and [URA planning boundaries](https://data.gov.sg/datasets/d_2cc750190544007400b2cfd5d7f53209/view) are available under the [Singapore Open Data Licence](https://data.gov.sg/open-data-licence). See architecture.md for period and marker definitions.

## Architecture

```mermaid
flowchart TD
    A[LTA, HDB, URA / data.gov.sg] --> B[Python: retrieve CSV and GeoJSON]
    X[ECB historical ZIP] --> Y[Python validation and browser calculations]
    Y --> E
    B --> C[Pandas: validate and transform]
    C --> D[Calculate metrics and narratives]
    D --> E[Standalone HTML with Plotly or SVG]
    E --> F[Actions validates all three stories]
    F --> G[GitHub Pages deployment]
    G --> H[DataLens website and interactive story]
```

The processing layer runs independently of the static presentation layer. The COE dashboard embeds Plotly locally; visitors do not need Python, a database or a running application server. GitHub Actions publishes a static artifact.

| Layer | Technology | Responsibility |
|---|---|---|
| Source | LTA, HDB and URA / data.gov.sg | Auctions, sales and boundaries |
| Ingestion | Python, requests | Download CSV and GeoJSON |
| Transformation | Pandas | Validation, cleansing and derived metrics |
| Analytics | Python | Deterministic descriptive narratives |
| Visualisation | Plotly and SVG | Interactive standalone HTML |
| Presentation | HTML, CSS, JavaScript, JSON | Responsive website and story embedding |
| Version control and hosting | Git, GitHub, GitHub Pages | Source and generated artifact publishing |

AI-assisted engineering supports development; no runtime LLM or paid AI API is required.

## Repository structure

```text
index.html                                 Homepage and platform overview
scripts/01_coe_roller_coaster.py            COE ingestion, analytics and HTML generation
visualizations/01_coe_roller_coaster.html   Generated interactive dashboard
stories/coe-roller-coaster.html             Public story page
stories/story-template.html                Template for future stories
scripts/02_hdb_property_explorer.py         HDB ingestion and aggregate generation
scripts/hdb.html                           Embedded explorer template
visualizations/02_hdb_property_explorer.html  Standalone explorer
stories/hdb-property-explorer.html          HDB story page
scripts/03_global_currency_race.py         ECB retrieval and standalone build
scripts/currency.html                      Currency story layout and styles
scripts/currency.js                        Shared currency calculations and interactions
assets/currency-world.svg                  Natural Earth map embedded at build time
stories/global-currency-race.html          Global story wrapper
visualizations/03_global_currency_race.html  Generated currency story
assets/                                    Branding and static chart preview
css/site.css                               Shared responsive styling
js/site.js                                 Configuration, embedding and frame sizing
site-config.json                           Story and repository configuration
architecture.md                            Original architecture documentation
requirements.md                            Original product scope and acceptance checks
.nojekyll                                  Static Pages hosting
```

Development metadata from the original Manus export may also be present; Manus is not required at runtime. This README describes the evolved implementation; original design documents may retain earlier assumptions.

## Run locally

Install Python 3 and the required packages (use an activated Conda environment if preferred). From the repository root:

```bash
python -m pip install -r requirements.txt
python scripts/03_global_currency_race.py
python -m http.server 8000 --bind 127.0.0.1
```

Open [the local homepage](http://127.0.0.1:8000/) or [the COE story](http://127.0.0.1:8000/stories/coe-roller-coaster.html). Use HTTP rather than opening the homepage directly from disk because the site loads JSON configuration using `fetch`.

The commands above refresh [the currency story](http://127.0.0.1:8000/stories/global-currency-race.html) only. To refresh the Singapore outputs separately, run `python scripts/01_coe_roller_coaster.py` and `python scripts/02_hdb_property_explorer.py`, allowing at least 18 seconds between processes. The COE generator opens a browser on success. See the [engineering journal](engineering-journal.md) for V1.3 verification.

## Social link previews

The homepage and each public story use static Open Graph tags in the HTML head. The PNGs in `assets/*-social.png` are branded snapshots of real DataLens visualisations. Daily refreshes update the interactive HTML and leave the social images and page metadata intact. Recapture the images manually when their content needs updating.

For a new story, copy `stories/story-template.html`, follow its head comment and supply a 1200 × 630 PNG. Check that the finished page contains no `STORY_` tokens, template copy or noindex directive. Use one canonical URL under `https://cloud-learner67.github.io/datalens/` and the same URL for `og:url`. Check the static source for one copy of each tag and verify the image type, dimensions and alternative text.

### Check previews after publishing

1. Open each public URL below and its `og:image` URL in a signed-out browser. Confirm that the page and PNG load directly.
2. Sign in to [LinkedIn Post Inspector](https://www.linkedin.com/post-inspector/), paste one page URL and select **Inspect**.
3. Compare the returned preview and metadata with the intended title, description, image and canonical destination. Check for crawl warnings. Repeat for each URL.
4. If a preview is stale, verify that the deployed page source and image match the new files, then inspect the page again. Check the link in a new draft before sharing.

| Public page | Expected image |
|---|---|
| [index.html](https://cloud-learner67.github.io/datalens/) | `assets/datalens-social.png` |
| [stories/coe-roller-coaster.html](https://cloud-learner67.github.io/datalens/stories/coe-roller-coaster.html) | `assets/coe-social.png` |
| [stories/hdb-property-explorer.html](https://cloud-learner67.github.io/datalens/stories/hdb-property-explorer.html) | `assets/hdb-social.png` |
| [stories/global-currency-race.html](https://cloud-learner67.github.io/datalens/stories/global-currency-race.html) | `assets/currency-social.png` |

## Refresh and publish

Run any generator locally. In Jupyter from the repository root use %run scripts/02_hdb_property_explorer.py. Run isolated tests with python -m unittest discover -s tests.

The existing refresh-coe.yml workflow runs daily at 06:17 SGT, on main pushes and by manual dispatch on main. Python 3.13 runs COE, HDB and currencies in sequence. All three outputs must pass validation before Pages upload and deployment. No generated changes are committed by the workflow. Verify the first combined run in [Actions](https://github.com/cloud-learner67/datalens/actions) after release.

## COE data quality and analytical methodology

- Required source columns, valid months, bidding rounds and categories are checked.
- Identical duplicate rows are removed; conflicting records for the same month, round and category cause execution to fail.
- Invalid numeric values are treated as missing; missing values are not imputed. Zero or missing quotas do not produce a bidding-pressure ratio.
- Bidding pressure is bids received divided by available quota.
- Historical year comparisons use matching month and bidding round when available. Premiums are nominal Singapore dollars; historical averages are based on available observations, not inflation-adjusted values.
- Plotting positions on the first and fifteenth of each month distinguish bidding rounds; they are not actual bidding dates.
- Category eligibility has changed over time. Descriptive associations do not establish causation.
- The previous HTML is retained if retrieval or dashboard generation fails before replacement; no simulated data is substituted.

## Architecture decisions and limitations

| Decision | Rationale / trade-off |
|---|---|
| Static hosting | Minimal infrastructure and maintenance; no server-side queries |
| Generated HTML | Portable interactive stories; artifacts must be regenerated to refresh data |
| Deterministic analytics | Explainable, reproducible insights without inference costs |
| Sequential refresh | Any generator can block a new deployment |

The homepage chart thumbnail is a static snapshot and may need manual recapture after chart changes. Same-origin embedding supports automatic frame sizing; external cross-origin embeds may require scrollbars or direct opening. The platform has no required paid API or database. Public GitHub Pages hosting is intended to have no recurring hosting charge within applicable [service limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits); this is not a cost or availability guarantee.

## Roadmap

| Enhancement | Status |
|---|---|
| Public website and first interactive story | Implemented |
| Live source retrieval and dynamic insights | Implemented |
| Manual refresh and publishing | Implemented |
| Scheduled refresh with GitHub Actions | Configured, combined deployment pending verification |
| Operational freshness checks and failure notifications | Planned |
| Additional stories and reusable processing components | Planned |
| AI-powered analytical features where justified | Exploratory |

## Data attribution

Source: Land Transport Authority (LTA), [COE Bidding Results / Prices](https://data.gov.sg/datasets/d_69b3380ad7e51aff3a7dcc84eba52b8a/view), made available under the [Singapore Open Data Licence](https://data.gov.sg/open-data-licence).

DataLens is an independent visualisation initiative, not an official LTA product. Refer to each story for its retrieval timestamp, methodology and limitations.
