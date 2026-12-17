# DataLens — Product Requirements (V1.3)

## Purpose

Present trustworthy public-data stories in a professional, accessible portfolio demonstrating data architecture, engineering, analytics and AI-assisted development. Keep the product story-first, portable and economical.

## MVP functional requirements

| ID | Requirement |
|---|---|
| R1 | Responsive homepage with Singapore and Global stories; feature the COE story prominently with a genuine chart preview and clear available/planned states. |
| R2 | Shareable COE, HDB and currency stories. Five additional stories remain planned without fabricated charts or claims. Preserve navigation, breadcrumb, direct-open fallback and interactive Plotly controls. |
| R3 | Retrieve current official LTA data on manual script execution; validate schema, exercise/category keys and numeric values; reject conflicting duplicates and avoid imputation. |
| R4 | Generate standalone HTML with premium KPIs, historical trends, bidding pressure, and five dynamic market insights: one-year movement, five-year movement, A/B spread, historical perspective and latest bidding pressure. |
| R5 | Display source, licence, retrieval timestamp, coverage and methodology. Distinguish observed relationships from causal claims. |
| R6 | Support bundled or configurable external HTML and preview-image URLs; retain same-origin content sizing and cross-origin fallback. |
| R7 | Under the Hood distinguishes implemented processing, scheduled refresh and hosting from future work. About explains purpose and engineering philosophy; profile links must be genuine and optional. |
| R8 | Provide reusable story template, execution instructions and architecture documentation. |
| R9 | Maintain professional navy, teal and off-white styling, readable typography, keyboard focus and responsive layouts. |
| R10 | Publish through GitHub Pages and verify the public website and repository after changes. |

## Technical and release constraints

- Static HTML/CSS/JavaScript/JSON; Python, Requests, Pandas and Plotly for generation only.
- No production backend, database, authentication, LLM inference, paid API, tracking, advertising or build framework required.
- Relative paths must support nested GitHub Pages URLs; production must not depend on Manus.
- Failed refreshes must not replace the published artifact with simulated or incomplete data.
- Validate all three generators before Pages deployment. The preview image is static and may require manual replacement.

## Acceptance checks

| ID | Check | Current evidence |
|---|---|---|
| R1–R2 | Homepage and COE story load publicly; planned stories remain clearly marked. | Public access user-verified; planned-state regression check recommended. |
| R3–R4 | Script retrieves and validates data, generates HTML and five insights. | Successful execution and enhanced output reviewed; full edge-case tests not recorded. |
| R5 | Attribution, timestamp and methodology visible. | Output reviewed; methodology disclosure interaction should be checked after changes. |
| R6 | Local/same-origin sizing and external fallback work. | Original design requirement; dedicated regression test not recorded. |
| R7–R8 | Accurate implementation status and documentation. | About updated; documentation revised, publication pending. |
| R9 | Desktop and mobile readable and usable; keyboard focus and tablet layout checked. | Desktop and mobile accepted by user; keyboard/tablet checks not separately recorded. |
| R10 | Public Pages deployment and repository accessible. | User-verified. |

## V1.2 acceptance

- Default to four-room sales. Compare the latest twelve completed months with the prior twelve and show SGT retrieval time.
- Link HDB town selection, four map metrics, ranked counts and quarterly national comparisons. Retain unmapped towns and suppress low-sample medians. Provide a national 2017 budget comparison.
- Validate live downloads and the standalone artifact locally. Verify both embedded stories, small screens and failure handling. Confirm the combined Pages deployment separately after release.

### Local verification on 16 December 2026

Live ingestion found 247,002 records, zero invalid rows, 55 planning areas and proxies for all 26 towns. Four isolated tests passed, covering calculations, invalid input, missing months, proxy handling and output preservation. Headless Edge exercised the staged site at 1366, 390 and 320 pixels, including map selection, flat types, metrics, history, budget and disclosure sizing. The COE plot rendered. Workflow YAML parsed locally. The combined GitHub-hosted run and Jupyter display remain unverified.

## V1.3 currency acceptance

- Retrieve the full ECB archive on every build. Reject invalid rates and duplicate observations. Keep the previous output on failure.
- Default to SGD 1,000 in JPY ten years ago. Report actual comparison dates, differences and conversion limitations.
- Compare against SGD by default with USD, EUR, JPY, MYR and CNY. Support other latest-quoted currencies, 1, 3, 5, 10 and 20 years and full history. Disclose missing endpoints and gaps.
- Use current currency areas with attribution, symmetric movement colours and a separate unavailable state. Share monthly observations across Race, Trends and Individual. Keep playback opt-in.
- Include deterministic insights, all-currency rankings, dates, sources and methodology. Preserve the existing site and daily publication gates.

## Deferred scope

Five additional data stories and their pipelines, automated preview regeneration, monitoring and notifications; AI-generated insights; custom domains; monetization; accounts and tracking. These are not MVP commitments.

## Release approach

Review generated output locally, inspect Git changes, commit intended files, push to main and verify Pages deployment. Keep each enhancement small and distinguish implemented functionality from planned work. Acceptance evidence above reflects the current conversation, not a comprehensive independent test audit.
