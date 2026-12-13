# DataLens — Product Requirements

## Purpose

Present trustworthy public-data stories in a professional, accessible portfolio that demonstrates an interest in data architecture, data engineering, analytics and AI. Keep the product story-first, portable and economical.

## Required in this proof of concept

1. A responsive Home page introduces DataLens and organizes the Singapore and Global stories. Immediately below the introduction, feature **The COE Roller Coaster** as the first available story, with a concise description, a visual preview cropped from the supplied visualization, and a prominent link to its full interactive page. Give the available story more prominence than planned stories. Remaining visualization cards use a consistent two-column desktop grid and one-column mobile layout, topic-relevant lightweight icons, readable full-width titles and descriptions below titles, and clear available/planned states.
2. Exactly one story is implemented: **The COE Roller Coaster**, on its own shareable page. Embed the supplied `01_coe_roller_coaster.html` as the actual visualization without changing its analytical logic or data; preserve Plotly controls, attribution, retrieval time, methodology and limitations. Keep the outer story page limited to the site navigation, breadcrumb, a discreet independent-open link, and the visualization; do not duplicate the embedded title or description. Offer an independent-open link if embedding fails.
3. The three other Singapore stories and four Global stories are labeled planned. Do not show fabricated charts, estimates or statistics.
4. The COE page loads a locally hosted file during preview, or a configurable stable external HTML URL for production. If external HTML is refreshed in place, DataLens must not need a rebuild. Keep layout and source selection separate. The featured thumbnail defaults to a crop of the supplied file; an optional stable HTTPS preview-image URL may be configured so the image can also be refreshed without rebuilding the website. Measure and resize local or same-origin HTML to its content, including native disclosures, so the outer page avoids excess blank space and nested scrollbars. A separate-origin iframe cannot be measured by browser security; use a responsive height fallback, keep the independent-open link visible, and document this limitation.
5. Under the Hood explains the intended path exactly as `Public Data Sources → Python → Plotly HTML → GitHub Actions → GitHub Pages → DataLens` and clearly distinguishes the current source/artifact/site preview from planned automated refresh and production deployment.
6. About describes the project creator's focus areas without inventing a name, biography, credentials or profile URLs. Keep LinkedIn and GitHub settings configurable and blank until supplied.
7. Provide a reusable, clearly documented story-page template and static-host deployment instructions.
8. Provide a responsive professional navy, teal, and off-white design with readable type, strong contrast, working keyboard focus, intuitive navigation, and no horizontal overflow on common desktop, tablet and mobile widths. Navigation and technical labels must remain comfortably legible at small widths; the architecture diagram retains its implemented/planned distinction and stacks vertically on smaller screens.

## Technical and release constraints

- Static, exportable HTML/CSS/JavaScript/JSON. No database, backend application logic, authentication, LLM, paid API, build framework, analytics, ads, visitor tracking, or new runtime dependency.
- Keep source paths relative and test under a nested base path so GitHub Pages project sites can work.
- The Manus preview may use its managed static development server; production must not require Manus hosting.
- Stay in preview for owner review. Do not publish publicly, connect a custom domain, purchase/enable services, or build the deferred data-refresh automation.

## Explicitly out of scope

The remaining seven visualizations; their charts and underlying data pipelines; scheduled jobs or GitHub Actions; monetization; custom domains; fabricated creator details; public deployment; added products, user accounts, or tracking.

## Acceptance checks

- Homepage and `/stories/coe-roller-coaster.html` load; story content and local source are real files.
- The featured homepage preview is derived from the supplied visualization and contains no fabricated values, charts or claims.
- The included visualization file matches the supplied artifact byte for byte and retains its embedded Plotly JavaScript and original data/source/methodology markup.
- The story source selector can be pointed at an HTTPS static HTML URL by editing `site-config.json`; the embed and direct-open link use that selection. The featured image can optionally use a stable HTTPS image URL in the same configuration.
- All seven future cards say planned and contain no chart or numerical claims.
- External HTML and, when configured, its preview image can refresh at stable URLs without rebuilding DataLens.
- On desktop, tablet and mobile, the available story stands out, cards remain aligned without awkward wrapping or overlap, labels are legible, and the architecture path remains readable; the story page has no duplicated heading, nested local scrollbar or unnecessary blank frame space.
- Local and same-origin disclosure changes resize the frame in both directions; a cross-origin limitation and independent-open fallback are clearly documented.
- No analytics or tracking code is added; no public deployment is triggered.
