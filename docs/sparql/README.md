# SPARQL browser

The page at `sparql/` queries selected static files in a Web Worker using Comunica. GitHub Pages serves all required files. No SPARQL endpoint, API key, build step or external runtime service is required.

## Sources

- WIDOCO ontology from `docs/ontology.ttl` (selected by default).
- PolyMoDO schema from `schema/polymodo.owl`. This particular file contains Turtle despite its extension.
- Integrated data from `integration/results/combined.ttl`. Select it with either ontology file to query both schema and data.

The two ontology files overlap. Usually select only one. Selecting an example resets the source selection to its recommended file. Integrated examples select the integrated data file. Queries operate on asserted RDF, without OWL reasoning. The display is limited to 1,000 rows or statements. Cancel terminates the worker. Remote query sources are disabled.

## Updating published copies

After changing the schema or integrated data, run from the repository root

```sh
python3 scripts/sync_sparql_sources.py
```

Commit the updated files under `docs/sparql/data/` with the source changes. The script also copies `integration/ATTRIBUTION.md`. Review third-party redistribution rights before publishing integrated data. The integration documentation describes source limitations and attribution.

## Local preview

```sh
python3 -m http.server 8000 --directory docs
```

Open `http://localhost:8000/sparql/`. Browsers generally restrict workers and fetch requests from file URLs.

## Maintenance

- Update examples in `browser.js` and available sources in `sources.js`.
- Preserve the link in `docs/index-en.html` when regenerating WIDOCO output.
- `comunica-browser.js` is the vendored official Comunica v4 browser build from https://rdf.js.org/comunica-browser/versions/v4/engines/query-sparql/comunica-browser.js . Its bundled notices are in `comunica-browser.js.LICENSE.txt`. Replace both files from the same release when updating.
