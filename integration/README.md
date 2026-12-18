# Integration

## Run
Install Python dependencies: `python -m pip install -r requirements.txt`.
From a checkout at the pinned commit, choose the schema directory:
```sh
python run.py --schema /path/to/polymodo/schema --sources ./sources --out ./new-results
```
The open PoLyInfo dump files and small selected, locally transcribed source excerpts are included for replay, NOT the entirety of CRIPT or PolyMat. Check third-party rights before including the latter in a public repo; see ATTRIBUTION.md. The CRIPT staging namespace `urn:cript:field:` is local, not an official CRIPT ontology. For larger sources, use an authorized export and update the mapping with a reviewed profile, not just the pilot selectors.

Outputs include RDF/TXT validation reports, per-source and combined ABoxes, and counts of explicit ABox statements and matched shape targets. Optional RDFS pass materializes subproperty/domain/range entailments; no inference pass still supplies the schema for class hierarchy. The negative-control graph deliberately has a string DOI and should fail. The hypothetical domain widening is only evaluated in copied in-memory graphs; never overwrites the source.

## Main results
| Input | Source triples | Generated triples | Explicit instances | No inference | RDFS |
|---|---:|---:|---:|---|---|
| PoLyInfo (3 open RDF files) | 4786 | 3909 | 1274 | Pass | Pass |
| CRIPT Calabrese excerpt (staging RDF) | 108 | 99 | 31 | Pass | Pass |
| CRIPT Cao excerpt (staging RDF) | 51 | 46 | 15 | Pass | Pass |
| PolyMat RDF excerpt | 149 | 118 | 43 | Pass | 3 violations |
| Combined | 5094 | 4172 | 1363 | Pass | 3 violations |

The combined coverage count is 23 of 199 class-target shape/class pairs (including subclass relationships), and 59 of 453 subject-predicate-target shape/predicate pairs. This is a **target-activation proxy**, not a count of all constraints exercised, and it does not prove data completeness. The current shape set has zero sh:minCount constraints. A negative control produces one violation. The hypothetical domain widening produces a passing RDFS result on the combined graph.

## Mapping and limitations
- PoLyInfo source IDs retained; 44 homopolymers, 372 curated records and 335 references. Citations and journal nodes receive deterministic IRIs. The source spelling dct:referecens is queried intentionally. 325 reference instances have at least one DOI; 3 have two, so 328 DOI statements. No unsupported experiment events or missing conditions invented. Author-list strings are not split into fabricated Agent resources. 512 links matched the selected bibliographic records.
- CRIPT uses stable source-local identifiers for uid-bearing nodes and occurrence-local identifiers for other nodes. Two example graphs were manually selected from public rendered files, not API ingestion. PhysicalProcess is scoped to these particular physical procedures. Only mw_d numeric values are mapped as generic Property/Quantity; method labels and missing units do not justify measurement activities or a polymer molecular-weight value. The Cao nested prerequisite record was selected; a distinct top-level record with similar name appears to have inconsistent product information, so do not claim complete full-file coverage.
- PolyMat example data is independently authored illustrative RDF, not proof of real experimental observations. Exact RDF facts excerpted without copying ontology declarations. General property classes are retained if no semantically exact target subclass exists; do not equate ultimate tensile strength with stress at break. Unit lexical values are normalized to strings using a curated dictionary; numerical values retained without conversion. Gas, solvent and derived relations are not all mapped, and equipment is linked at experiment scope, not inferred as the method's instrument. No experimental results, quantities or units fabricated.
- Source coverage is intentionally selective; one successful graph does not imply all source classes fit. NanoMine/MaterialsMine access not obtained; cannot report a result for it.
- Five small CQ-style queries provided (not complete 38-CQ evaluation). Their example counts are in results/cq-smoke-counts.json. They query the union with schema class hierarchy, not an inferred or reasoned OWL graph. Counts measure solutions, not distinct material records across source systems.
- No OWL imports or external equivalences are added. No claim of OWL consistency from SHACL alone.

## Quarantined combined graph

`results/combined.ttl` currently excludes four `hasResultProperty` links from
PolyMat experiments 39, 40 and 530. They are preserved in
`results/combined-quarantined.ttl`. These links entail `hasProperty` under
RDFS, whose SHACL domain permits Material or Process. Both validation modes
now conform for the combined graph. The original graph is the union of the two
files.

The table above and `results/summary.json` describe the original mapping.
Running `run.py` regenerates the unfiltered graph and reports. To reapply the
separation, run `python quarantine_violations.py` from this directory after
regeneration. The script validates before writing and expects the four links
to be present. Per-source reports remain unchanged.
