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

Seven additional stories are planned, not yet live. Data retrieval and HTML generation are implemented; scheduled refresh and publishing are not yet automated.

## Architecture

```mermaid
flowchart TD
    A[LTA / data.gov.sg] --> B[Python: retrieve CSV]
    B --> C[Pandas: validate and transform]
    C --> D[Calculate metrics and narratives]
    D --> E[Plotly: standalone HTML]
    E --> F[Git commit and push - manual]
    F --> G[GitHub Pages deployment]
    G --> H[DataLens website and interactive story]
```

The processing layer runs independently of the static presentation layer. The generated HTML embeds Plotly locally; visitors do not need Python, a database or a running application server. The current operating model is manual execution and Git publishing, followed by GitHub Pages deployment.

| Layer | Technology | Responsibility |
|---|---|---|
| Source | LTA / data.gov.sg | Public COE dataset |
| Ingestion | Python, requests | Download fresh source CSV |
| Transformation | Pandas | Validation, cleansing and derived metrics |
| Analytics | Python | Deterministic descriptive narratives |
| Visualisation | Plotly | Interactive standalone HTML |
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
python -m pip install requests pandas plotly
python scripts/01_coe_roller_coaster.py
python -m http.server 8000 --bind 127.0.0.1
```

Open [the local homepage](http://127.0.0.1:8000/) or [the COE story](http://127.0.0.1:8000/stories/coe-roller-coaster.html). Use HTTP rather than opening the homepage directly from disk because the site loads JSON configuration using `fetch`.

The script retrieves fresh data and writes `visualizations/01_coe_roller_coaster.html`. The output directory is included in the repository. A successful run opens the generated dashboard in a browser.

## Refresh and publish

From the repository root, run the script as above. Verify the latest exercise, retrieval timestamp, analytical narratives and interactive controls. Then review and publish the generated artifact:

```bash
git status
git diff --stat
git add visualizations/01_coe_roller_coaster.html
git commit -m "Refresh COE data"
git push origin main
```

If the script or other source files were intentionally changed, review and stage those separately as appropriate. If no files changed, no commit is necessary. Check the [deployment workflow](https://github.com/cloud-learner67/datalens/actions) and verify the live story after deployment.

## Data quality and analytical methodology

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
| Manual refresh | Simple initial operating model; freshness depends on execution and publication |

The homepage chart thumbnail is a static snapshot and may need manual recapture after chart changes. Same-origin embedding supports automatic frame sizing; external cross-origin embeds may require scrollbars or direct opening. The platform has no required paid API or database. Public GitHub Pages hosting is intended to have no recurring hosting charge within applicable [service limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits); this is not a cost or availability guarantee.

## Roadmap

| Enhancement | Status |
|---|---|
| Public website and first interactive story | Implemented |
| Live source retrieval and dynamic insights | Implemented |
| Manual refresh and publishing | Implemented |
| Scheduled refresh with GitHub Actions | Planned |
| Operational freshness checks and failure notifications | Planned |
| Additional stories and reusable processing components | Planned |
| AI-powered analytical features where justified | Exploratory |

## Data attribution

Source: Land Transport Authority (LTA), [COE Bidding Results / Prices](https://data.gov.sg/datasets/d_69b3380ad7e51aff3a7dcc84eba52b8a/view), made available under the [Singapore Open Data Licence](https://data.gov.sg/open-data-licence).

DataLens is an independent visualisation initiative, not an official LTA product. Refer to each story for its retrieval timestamp, methodology and limitations.
