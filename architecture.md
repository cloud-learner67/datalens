# DataLens — Architecture & Design

## Product and design direction

DataLens is a public-data storytelling portfolio: its evidence and interactive stories lead; the technology stays quiet. The approved direction is a restrained editorial data journal, informed by clear analytical publications rather than a SaaS dashboard.

### Design system

- **Principles:** start with the question; keep sources and status explicit; let the original visualization own its analysis; keep every addition portable and lightweight.
- **Palette:** warm off-white `#F6F7F5` and white surfaces frame deep ink navy `#142B3B`; DataLens teal `#087F8C` marks active stories, actions, and analytical wayfinding. Muted slate supports metadata. Amber is reserved for planned states, not performance claims.
- **Layout:** compact editorial header and modest introduction lead into a featured COE story with a real chart preview, followed by a two-column desktop/single-column mobile grid of icon-led story cards. The available story is visually emphasized over planned cards. The COE page keeps the site navigation and breadcrumb, then gives the original interactive visualization the available width without a duplicate outer headline or decorated shell.
- **Signature motifs:** a custom small-window logomark suggesting a lens over a data grid; fine teal rules beside section labels; compact teal and amber availability states.
- **Interaction:** ordinary links, clear focus states, native semantic disclosures, and a preserved original Plotly embed. The homepage chart preview is cropped from the supplied visualization, not fabricated; an optional stable HTTPS image URL can keep it current alongside external HTML. Local/same-origin frame height follows the visualization's main content, including disclosure open/close changes. A separate-origin source uses a responsive fallback height because the browser will not expose its document to the parent. No decorative motion, tracking, or unnecessary controls.
- **Typography:** system sans-serif for UI and navigation; a restrained system serif for selected editorial headings. Card titles and descriptions have independent full-width rows and comfortable line-height. Navigation and technical step labels remain legible on smaller screens. No remote font dependency.
- **Brand:** “See the world differently through data.” Clear, curious, evidence-minded. Headlines ask concrete questions; microcopy explains state rather than selling. Example: “What does bidding pressure add to the price story?” and “Seven stories are planned; no results are shown before their data is ready.”
- **Wordmark:** the DataLens name paired with an original inline SVG mark of three measured columns inside a fine rectangular frame.

## Technical architecture

- **Format:** plain HTML, CSS, JavaScript, JSON and a standalone supplied Plotly HTML document. No build step, framework, app server, database, APIs, or third-party runtime dependencies are introduced.
- **Routes:** `index.html` is the landing page; `stories/coe-roller-coaster.html` is the implemented, shareable story page; `stories/story-template.html` is the reusable static source template. All remaining stories are presented as planned on the home page.
- **Visualization integration:** `visualizations/01_coe_roller_coaster.html` remains a byte-for-byte copy of the supplied artifact. `site-config.json` selects either its local relative URL (empty external URL) or one stable public HTTPS HTML URL, and optionally selects the featured preview image from a stable HTTPS URL. The story page reads this small JSON file at runtime and links directly to whichever source it embeds. Replacing the HTML and optional image at their stable URLs requires no DataLens rebuild; switching either URL only requires changing static configuration.
- **Frame sizing:** same-origin content uses the visualization's `main` element as its height source and observes it with `ResizeObserver` plus a native `toggle` event listener. This avoids using iframe viewport `scrollHeight`, which cannot shrink after a disclosure expands. Cross-origin content cannot be measured without cooperation from its source; a responsive height fallback and independent-open link remain available. Where DataLens and the visualization share an origin (for example, separate paths on `USERNAME.github.io`), browser access and automatic sizing work.
- **Under the Hood flow:** a status-coded diagram shows `Public Data Sources → Python → Plotly HTML → GitHub Actions → GitHub Pages → DataLens`. The supplied artifact and preview site are available; automated refresh and production deployment remain planned.
- **Preview:** Python's standard-library HTTP server serves the files locally; the managed project runtime serves the same static folder on port 3000 for preview. This server is development/preview-only, not a production dependency.
- **Deployment:** the root static files can be served by GitHub Pages or another static host. Cross-origin iframe embedding requires the visualization host to allow browser framing; the supplied standalone HTML and its source data remain independently available.
- **Portability:** relative page, asset, and configuration paths support both a domain-root deployment and a GitHub Pages project subpath.

## Operating boundary

Implemented: the DataLens shell, a featured COE card with an actual chart crop, responsive story cards, the original COE embed, local/external source selection, optional preview-image source selection, local/same-origin content-aware frame sizing, the reusable story template, and the preview website. The current COE HTML was independently produced using Python and Plotly; DataLens does not refresh its data. Planned/not implemented: the other seven visualizations, automated Python data refresh and validation, scheduled GitHub Actions refresh jobs, production GitHub Pages deployment, custom domains, monetization, and any personal name or profile URLs.
