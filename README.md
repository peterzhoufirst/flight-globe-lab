# Flight Globe Lab

`flight-globe-lab` builds a single-file Three.js visualization at `dist/flight_globe.html` from a validated airport and route dataset.

## Data Source Status

This repository currently uses **sample data**, not real Flightradar24 traffic.

Reason: `FLIGHTRADAR24_API_KEY` was not provided in the environment during generation, so the official Flightradar24 API was not called. The project does not scrape web pages and does not bypass Flightradar24 access restrictions.

The sample dataset is labeled in:

- `data/sample_flights.json`
- `reports/data_validation_report.md`
- `dist/flight_globe.html`

Airport records use real-world airport identifiers and coordinates to make the globe realistic. Route records are deterministic sample network edges generated locally to match the required shape of 70 airports and 435 routes. They are not claimed to be observed Flightradar24 flights.

## Project Structure

- `README.md`
- `data/airports.json`
- `data/routes.json`
- `data/sample_flights.json`
- `scripts/fetch_or_prepare_data.py`
- `scripts/validate_data.py`
- `scripts/build_single_html.py`
- `templates/flight_globe_template.html`
- `dist/flight_globe.html`
- `reports/data_validation_report.md`

## One-Command Flow

Run from the project root:

```bash
python3 scripts/fetch_or_prepare_data.py && python3 scripts/validate_data.py && python3 scripts/build_single_html.py
```

Or run each step:

```bash
python3 scripts/fetch_or_prepare_data.py
python3 scripts/validate_data.py
python3 scripts/build_single_html.py
```

Open the result directly in a browser:

```bash
open dist/flight_globe.html
```

## Validation Contract

The validation script checks that:

- airport count equals 70
- route count equals 435
- route endpoints exist in the airport table
- coordinates are valid latitude/longitude values
- `origin_iata + destination_iata` pairs are unique
- `distance_km > 0` for every route

The generated report must contain:

```text
validation_status = PASS
```

## Flightradar24 Official API Integration

`scripts/fetch_or_prepare_data.py` contains a safe integration placeholder. To connect real data:

1. Obtain legitimate Flightradar24 API access and confirm the endpoint terms.
2. Export `FLIGHTRADAR24_API_KEY` in the shell that runs the script.
3. Replace the placeholder mapping in `fetch_or_prepare_data.py` with official API calls or parsing of a legally exported file.
4. Normalize real records into the exact schemas used by `data/airports.json` and `data/routes.json`.
5. Re-run validation before rebuilding HTML.

Do not use web scraping or any method that bypasses access controls.

## Frontend Dependencies

The final HTML is a single file with inline CSS, inline application JavaScript, and embedded dataset JSON. It imports Three.js and OrbitControls from the `unpkg.com` CDN via an import map:

- `https://unpkg.com/three@0.160.0/build/three.module.js`
- `https://unpkg.com/three@0.160.0/examples/jsm/controls/OrbitControls.js`

Because of the CDN dependency, opening `dist/flight_globe.html` requires browser access to `unpkg.com`. The visualization does not fetch flight data at runtime. If the CDN cannot load, the page shows a visible error notice instead of silently staying blank.

## GitHub Pages Deployment

The generated page can be published through GitHub Pages so it is reachable from iPhone Safari with a public HTTPS URL. The deployment artifact is still the single HTML file at `dist/flight_globe.html`; no server-side code is required.

### Option A: Publish From `dist/`

Use this when you want to keep the current file path:

```bash
python3 scripts/fetch_or_prepare_data.py
python3 scripts/validate_data.py
python3 scripts/build_single_html.py
git add README.md data/ reports/ scripts/ templates/ dist/flight_globe.html
git commit -m "Build flight globe for GitHub Pages"
git push
```

In GitHub:

1. Open the repository settings.
2. Go to **Pages**.
3. Set **Build and deployment** to **Deploy from a branch**.
4. Select the branch you pushed, usually `main`.
5. If GitHub allows `/dist` as the publishing folder for the repository type, choose it. Otherwise use Option B below.

The public URL will be similar to:

```text
https://<github-user>.github.io/<repo-name>/flight_globe.html
```

Open that URL in iPhone Safari. The first load may take a little longer because Safari must download Three.js from the CDN and initialize WebGL.

### Option B: Publish As Root `index.html`

GitHub Pages commonly supports publishing from the repository root or `/docs`. If `/dist` is not available in your Pages settings, copy the built file to `index.html` before committing:

```bash
python3 scripts/fetch_or_prepare_data.py
python3 scripts/validate_data.py
python3 scripts/build_single_html.py
cp dist/flight_globe.html index.html
git add README.md data/ reports/ scripts/ templates/ dist/flight_globe.html index.html
git commit -m "Publish flight globe page"
git push
```

Then configure GitHub Pages to publish from the repository root. The public URL will be:

```text
https://<github-user>.github.io/<repo-name>/
```

### iPhone Safari Notes

- Use the HTTPS GitHub Pages URL, not a local `file://` path.
- Make sure the iPhone has network access to `https://unpkg.com`, because Three.js and OrbitControls are loaded from that CDN.
- If the CDN is blocked or unavailable, the page displays a visible Three.js load error notice.
- WebGL must be enabled in Safari. Modern iPhone Safari supports this by default.
- The embedded dataset remains sample data unless the data preparation script is connected to a legitimate Flightradar24 API/export source and validation is rerun.

## Visual Features

- dark space background with dense starfield
- higher-resolution procedural 3D Earth texture with clearer continents, oceans, coastline glow, polar ice, latitude/longitude grid haze, and subtle city-light emissive map
- bump-mapped surface and a translucent moving cloud layer
- stronger atmospheric rim glow
- 70 glowing airport points with larger invisible hover hit targets
- 435 glowing route arcs with layered halo/core strokes
- animated flight markers with per-route speed variation and extra pulses on longer or busier sample routes
- hover tooltip for airports and routes with improved route hit threshold and route highlight feedback
- right-side stats panel with data source and generated time
- drag rotation, wheel zoom, and slow auto-rotation

## Second-Round Visual Optimization Notes

The second pass keeps the existing data pipeline and single-file HTML output. It improves the generated template rather than replacing the app architecture: the same JSON payload is embedded by `scripts/build_single_html.py`, and `scripts/validate_data.py` still enforces the 70-airport / 435-route contract.

## Third-Round Visual Optimization Notes

The third pass focuses on a more realistic Earth read while keeping the same data flow. The procedural texture now uses built-in simplified continent polygons for North America, South America, Europe, Africa, Asia, Australia, Greenland, Madagascar, and Antarctica. It adds latitude-aware polar ice, clearer coastline/shelf glow, desert and mountain overlays, subtler clouds, reduced atmospheric overexposure, smaller flight particles, stronger hub airport glow based on route count, professional airport labels, and a visible CDN failure notice.
