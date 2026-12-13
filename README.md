# DataLens

A lightweight, static public-data storytelling site. The COE Roller Coaster page embeds the supplied standalone Plotly HTML; the other seven stories are identified as planned. The homepage features a genuine chart crop from that supplied file. No framework, build step, backend, database, paid API, tracking tag, or scheduled refresh job is included.

## Source layout

```text
.nojekyll                                  Keep Pages hosting static and build-free
index.html                                 Home, Singapore / Global stories, About, Under the Hood
stories/coe-roller-coaster.html            Dedicated interactive story URL
stories/story-template.html                Copy-ready source template (no sample data)
visualizations/01_coe_roller_coaster.html  Supplied standalone visualization, unmodified
assets/coe-feature-preview.png             Chart crop from the supplied COE visualization
assets/mark.svg                             Original DataLens site mark
assets/mark.png                             Project-panel logo asset
site-config.json                            Embed/preview URLs and blank creator/repository placeholders
css/site.css                                Shared responsive styling
js/site.js                                  Config loading, preview/embed selection and frame sizing
app.config.ts                               Webdev project branding metadata (not used at runtime)
manus-routes.json                           Managed preview route manifest
architecture.md                             Design and implementation architecture
requirements.md                             Product scope and acceptance checks
```

The visualization was copied byte-for-byte from the supplied file. The homepage preview is a crop of its actual COE premium chart; it adds no data, labels or analytical claims. The project is plain HTML, CSS, JavaScript and JSON, and all in-site links are relative so the same files can be hosted at a domain root or in a GitHub Pages repository subpath.

## Local preview

From the project root, run Python 3's built-in static server:

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open `http://127.0.0.1:8000/` for the landing page and `http://127.0.0.1:8000/stories/coe-roller-coaster.html` for the visualization. Use an HTTP server rather than opening the pages as `file://`; the pages load `site-config.json` with `fetch`.

## Configure a hosted visualization

Edit `site-config.json`:

```json
{
  "visualizations": {
    "coe": {
      "previewUrl": "https://USERNAME.github.io/coe-data/coe-feature-preview.png",
      "externalUrl": "https://USERNAME.github.io/coe-data/01_coe_roller_coaster.html",
      "localUrl": "visualizations/01_coe_roller_coaster.html"
    }
  },
  "creator": { "linkedinUrl": "", "githubUrl": "" },
  "repositoryUrl": ""
}
```

Use the public HTTPS URL of a standalone HTML file from a static host that permits iframe embedding. The browser loads `externalUrl` when it is set; leave it empty for the bundled local file. `localUrl` is relative to the site root and is the fallback when no external URL is set. `previewUrl` optionally selects the featured card's HTTPS image; leave it as `assets/coe-feature-preview.png` to use the bundled chart crop. If the configured remote image cannot load, the bundled image is used instead. DataLens measures the visualization's content when it is local or shares the site's origin (for example, separate paths on `USERNAME.github.io`). Creator and source-repository URLs are intentionally blank until the owner supplies real URLs.

Set the external HTML and, optionally, preview-image URLs once and publish the site/configuration. Later, an independent refresh workflow may replace either asset at its stable URL. DataLens adds a cache-busting query value to configured external HTML and preview-image requests, so refreshing the interactive story and matching preview does not require rebuilding or republishing DataLens. The refresh workflow and its schedule are not part of this proof of concept. Confirm that the HTML host allows framing and serves the files to visitors without credentials.

For local iteration, keep `externalUrl` empty and `previewUrl` set to its bundled image. To replace the local visualization, put the replacement at the same path or update `localUrl`; recapture the thumbnail from that real artifact if its chart changes. Keep attribution and methodology in the source visualization document.

## Reuse the story-page template

Copy `stories/story-template.html` to a descriptive path, replace its page title, breadcrumb and iframe title, and set `data-story-key`. Then add that key and a local or stable external HTML URL under `visualizations` in `site-config.json`. Add a landing-page card and its path/title to `manus-routes.json`. Do not expose a planned visualization as live until its real data story exists. The source template itself contains no chart or sample data.

## Deploy on GitHub Pages

1. Create a GitHub repository for the website and add the contents of this source folder at the repository root (including `index.html`, `assets/`, `css/`, `js/`, `stories/`, `visualizations/` and `site-config.json`).
2. Push the site files to the default branch, usually `main`.
3. In the repository, open **Settings → Pages**. Under **Build and deployment**, choose **Deploy from a branch**, select `main` and the `/ (root)` folder, then save.
4. Wait for the Pages deployment, then test the homepage and `/stories/coe-roller-coaster.html` URL. Relative paths are used, so a project site at `https://USERNAME.github.io/REPOSITORY/` works as well as a user site.
5. If the visualization lives in a separate Pages project, set its stable public HTML URL in `site-config.json` before publishing the DataLens configuration. If desired, configure a stable hosted preview-image URL beside it.

No Node installation, bundler, database, environment secret or Manus runtime is required for production hosting. Optional external visualization and image URLs depend on their chosen static host; no separate DataLens backend is required.

## Costs and operating model

Expected required recurring website hosting cost: **$0/month** when the site and visualization are hosted as public repositories on GitHub Pages. GitHub's official documentation says Pages is available for public repositories on GitHub Free; the published site limit is 1 GB and the soft bandwidth limit is 100 GB/month. These limits may change, and this is not a service-level guarantee. Standard GitHub-hosted Actions runner usage is free for public repositories; no Actions job is configured here. Optional custom-domain registration would be a separate fee set by the chosen registrar and is not required.

This build introduces no paid API, paid font, visitor analytics, ads, or database. Public data endpoints and usage terms depend on future sources. The Manus preview project is for review only; this site does not need Manus hosting after export. No public deployment, purchase, scheduled task or refresh workflow was performed.

Official cost/limit references (checked December 2026): [GitHub Pages limits and availability](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) and [GitHub Actions billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage).

## Known limitations

- A remote cross-origin iframe cannot expose its document height to the parent without cooperation from the visualization document. The bundled local document, and an external document on the same origin, are measured and resized automatically as content and native disclosures change. A cross-origin page uses a viewport-responsive estimated height; if its content grows substantially or a long disclosure is expanded, the iframe may show its own scrollbar. The direct-open link remains available. Hosting both pages under the same origin avoids this limitation.
- Some external hosts send headers that disallow iframes. Choose an HTTPS static host that permits framing; the source HTML can still be opened directly if embedding fails.
- The visualization data and its displayed retrieval timestamp are those in the supplied file. They are not refreshed by DataLens today. The bundled homepage chart crop is a static snapshot; if the story's data/chart changes, a future refresh process must replace the preview image as well to keep it current.
- The source/repository and creator-profile links stay as unconfigured placeholders until real URLs are added to `site-config.json`.
- The Manus preview and internal project dashboard are development tooling. The exported static site itself does not depend on Manus, and public deployment remains an owner action.
