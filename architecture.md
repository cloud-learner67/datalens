# DataLens — Architecture & Design

## Product and design direction

DataLens is a public-data storytelling portfolio: its evidence and interactive stories lead; the technology stays quiet. The approved direction is a restrained editorial data journal, informed by clear analytical publications rather than a SaaS dashboard.

### Design system

- **Principles:** start with the question; keep sources and status explicit; let the original visualization own its analysis; keep every addition portable and lightweight.
- **Palette:** warm off-white `#F6F7F5` and white surfaces frame deep ink navy `#142B3B`; DataLens teal `#087F8C` marks active stories, actions, and analytical wayfinding. Muted slate supports metadata. Amber is reserved for planned states, not performance claims.
- **Layout:** compact editorial header and modest introduction lead into a featured COE story with a real chart preview, followed by a two-column desktop/single-column mobile grid of icon-led story cards. The available story is visually emphasized over planned cards. The COE page keeps the site navigation and breadcrumb, then gives the original interactive visualization the available width without a duplicate outer headline or decorated shell.
- **Signature motifs:** a custom small-window logomark suggesting a lens over a data grid; fine teal rules beside section labels; compact teal and amber availability states.
- **Interaction:** ordinary links, clear focus states, native semantic disclosures, and a interactive Plotly embed. The homepage chart preview is cropped from the original visualization, not fabricated; an optional stable HTTPS image URL can keep it current alongside external HTML. Local/same-origin frame height follows the visualization's main content, including disclosure open/close changes. A separate-origin source uses a responsive fallback height because the browser will not expose its document to the parent. No decorative motion, tracking, or unnecessary controls.
- **Typography:** system sans-serif for UI and navigation; a restrained system serif for selected editorial headings. Card titles and descriptions have independent full-width rows and comfortable line-height. Navigation and technical step labels remain legible on smaller screens. No remote font dependency.
- **Brand:** “See the world differently through data.” Clear, curious, evidence-minded. Headlines ask concrete questions; microcopy explains state rather than selling. Example: “What does bidding pressure add to the price story?” and “Six stories are planned; no results are shown before their data is ready.”
- **Wordmark:** the DataLens name paired with an original inline SVG mark of three measured columns inside a fine rectangular frame.

## Technical architecture

```mermaid
flowchart TD
    A[LTA, HDB and URA / data.gov.sg] --> B[Python / Requests]
    B --> C[Pandas validation and transformation]
    C --> D[Deterministic analytical narratives]
    D --> E[Standalone Plotly and SVG stories]
    E --> F[Verify both files and assemble artifact]
    F --> G[GitHub Pages]
    G --> H[DataLens website]
    I[Daily GitHub Actions refresh] -.-> B
```

### Data processing

`scripts/01_coe_roller_coaster.py` retrieves the official CSV using the dataset download API, validates required columns and exercise/category keys, removes identical duplicates and rejects conflicting keys. Missing values are not imputed; negative numeric values are treated as missing. Bidding pressure is bids received divided by positive quota. Month and round determine plotting positions, not actual bidding dates.

The script calculates latest premiums, previous-exercise changes, matching one- and five-year comparisons, Category A/B spreads, historical peak and mean comparisons, and latest bidding pressure. Narratives are deterministic and descriptive, not forecasts or causal explanations. Plotly JavaScript is embedded in the generated HTML. The output is replaced only after generation succeeds; failed retrieval does not substitute simulated data.

### HDB explorer

The official Dataset Download API can return a signed file URL immediately or after polling. Each run downloads both sources anew. Invalid dates, nonpositive or nonfinite prices and areas, and empty town or type fields are counted and excluded. Monthly gaps block publication. Equal transactions remain because the source has no reliable transaction key.

The last eligible month is the earlier of the previous SGT calendar month and latest observed month. A month with records may still be revised. Two adjacent twelve-month windows supply medians, counts and percentage change. Per-square-metre values are divided before aggregation. Quarter and national medians use individual sales. A minimum of ten applies to each median and budget share. Counts remain visible below ten. Budget counts use inclusive sorted-price lookup at S$50,000 intervals. Prices are nominal and the mix of homes can change.

URA supplies 55 Polygon and MultiPolygon features with PLN_AREA_N. SVG uses equal local longitude and latitude scales with inverted latitude and rounded coordinates. Each point bisects the widest interior interval halfway up the largest exterior polygon. Matching names provide display locations only. Central Area uses Outram and Kallang/Whampoa uses Kallang. Unmatched names remain in the dropdown, rankings and totals and are reported beside the map. Keeping geography separate from aggregation prevents boundary mismatches from changing totals.

The generator inserts aggregate JSON and SVG paths into scripts/hdb.html and atomically replaces the standalone file after validation. The story wrapper uses the existing same-origin sizing code. No tiles or runtime services are required.

### Presentation and hosting

- Plain HTML, CSS, JavaScript and JSON; no production backend, database, authentication or build framework.
- `index.html` is the homepage; `stories/coe-roller-coaster.html` is the live story; `stories/story-template.html` supports future stories.
- `visualizations/01_coe_roller_coaster.html` is generated by Python. `site-config.json` selects the bundled relative URL or an optional stable external HTTPS URL and preview image.
- Same-origin frame sizing follows content using ResizeObserver and disclosure events, as specified in the original design. Cross-origin content uses a responsive fallback and independent-open link; external hosts must permit framing.
- Relative paths support repository-subpath hosting. Local preview uses `python -m http.server 8000 --bind 127.0.0.1`; production is independent of Manus.
- The homepage preview image is a static chart crop; it is not automatically regenerated.

## Operating model

Live site: https://cloud-learner67.github.io/datalens/

Repository: https://github.com/cloud-learner67/datalens

GitHub Actions runs COE then HDB on main pushes, manual dispatch on main and daily at 06:17 SGT. Validation precedes artifact assembly and deployment. A failure leaves the published site in place.

## Implementation status

| Capability | Status |
|---|---|
| Static website and COE story | Implemented and publicly deployed |
| Manual ingestion, validation and HTML generation | Implemented |
| Dynamic market insights | Implemented and user-verified |
| Desktop and mobile presentation | User-tested; mobile accepted for MVP |
| Scheduled refresh | Configured, combined cloud validation pending |
| Six additional stories | Planned |
| AI-generated narratives, custom domain, monetization | Not implemented |

## Architecture decisions and limitations

Keep infrastructure minimal; use deterministic calculations for explainability and static hosting for portability. Freshness depends on source publication and successful refresh runs. Category definitions may change over time. No availability SLA is asserted. The original frame-sizing design is retained, but detailed regression testing is not recorded here. Future automation must preserve validation and avoid publishing failed or incomplete outputs.
