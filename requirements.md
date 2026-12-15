# DataLens — Product Requirements (MVP)

## Purpose

Present trustworthy public-data stories in a professional, accessible portfolio demonstrating data architecture, engineering, analytics and AI-assisted development. Keep the product story-first, portable and economical.

## MVP functional requirements

| ID | Requirement |
|---|---|
| R1 | Responsive homepage with Singapore and Global stories; feature the COE story prominently with a genuine chart preview and clear available/planned states. |
| R2 | One live, shareable COE story; seven additional stories remain planned without fabricated charts or claims. Preserve navigation, breadcrumb, direct-open fallback and interactive Plotly controls. |
| R3 | Retrieve current official LTA data on manual script execution; validate schema, exercise/category keys and numeric values; reject conflicting duplicates and avoid imputation. |
| R4 | Generate standalone HTML with premium KPIs, historical trends, bidding pressure, and five dynamic market insights: one-year movement, five-year movement, A/B spread, historical perspective and latest bidding pressure. |
| R5 | Display source, licence, retrieval timestamp, coverage and methodology. Distinguish observed relationships from causal claims. |
| R6 | Support bundled or configurable external HTML and preview-image URLs; retain same-origin content sizing and cross-origin fallback. |
| R7 | Under the Hood distinguishes implemented manual processing and live hosting from planned scheduled automation. About explains purpose and engineering philosophy; profile links must be genuine and optional. |
| R8 | Provide reusable story template, execution instructions and architecture documentation. |
| R9 | Maintain professional navy, teal and off-white styling, readable typography, keyboard focus and responsive layouts. |
| R10 | Publish through GitHub Pages and verify the public website and repository after changes. |

## Technical and release constraints

- Static HTML/CSS/JavaScript/JSON; Python, Requests, Pandas and Plotly for generation only.
- No production backend, database, authentication, LLM inference, paid API, tracking, advertising or build framework required.
- Relative paths must support nested GitHub Pages URLs; production must not depend on Manus.
- Failed refreshes must not replace the published artifact with simulated or incomplete data.
- Manual refresh and deployment are the MVP operating model. The preview image is static and may require manual replacement.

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

## Deferred scope

Seven additional data stories and their pipelines; scheduled GitHub Actions refresh, automated preview regeneration, monitoring and notifications; AI-generated insights; custom domains; monetization; accounts and tracking. These are not MVP commitments.

## Release approach

Review generated output locally, inspect Git changes, commit intended files, push to main and verify Pages deployment. Keep each enhancement small and distinguish implemented functionality from planned work. Acceptance evidence above reflects the current conversation, not a comprehensive independent test audit.
