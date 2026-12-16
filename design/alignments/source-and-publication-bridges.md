# Source and Publication Bridge Specification

## Source and ontology bridge register

| ID | Resource | Resource type | PolyMoDO bridge scope | Mapping artifact | Status | Source |
| --- | --- | --- | --- | --- | --- | --- |
| S-01 | NanoMine Knowledge Graph | Polymer-nanocomposite KG/ontology | Formulation, processing, properties, result data, citations, and curation provenance. | NanoMine source profile with `skos` mappings and ingestion provenance. | source-profile | [Publication](https://doi.org/10.1007/978-3-030-62466-8_9) |
| S-02 | MaterialsMine Ontology | Materials ontology | Current NanoMine/MaterialsMine term crosswalk and public linked-data integration. | Version-pinned MaterialsMine mapping table. | source-profile | [Ontology record](https://bioportal.bioontology.org/ontologies/MATERIALSMINE) |
| S-03 | NanoMine schema | XML data schema | XML field-to-PolyMoDO ingestion/export mapping. | XML profile plus transformation provenance. | source-profile | [Publication](https://doi.org/10.1063/1.5046839) |
| S-04 | CRIPT | Polymer data model | Material, process, computation, data, and graph-record export/import. | CRIPT JSON/profile mapping. | source-profile | [Publication](https://doi.org/10.1021/acscentsci.3c00011) |
| S-05 | PolyDAT | Polymer-characterization schema | Characterization/species/transformation record exchange. | PolyDAT profile mapping. | source-profile | [Publication](https://doi.org/10.1021/acs.jcim.1c00028) |
| S-06 | PoLyInfo Ontology | BFO-based polymer ontology | Polymer substance, sample, molecular structure, polymerization, property, and identifier crosswalk. | Curated class/identifier mapping table. | source-profile | [Ontology](https://mdr.nims.go.jp/datasets/5a77680f-509b-4f16-b022-0d43a1cb90e6?locale=en) |
| S-07 | MDS-Onto | Materials-data-science ontology | Characterization-method and materials-data term crosswalk. | Per-method mappings only. | source-profile | [Publication](https://doi.org/10.1038/s41597-025-04938-5) |
| S-08 | MDO | Materials-design ontology | Structure, calculation, property, and design interoperability. | Comparative mapping table. | close-bridge | [Publication](https://doi.org/10.3233/SW-233340) |
| S-09 | EMMO | Materials-modelling ontology | Comparative modelling/simulation bridge. | Separate mediated mapping only. | close-bridge | [EMMO](https://emmc.eu/emmo/) |
| S-10 | CHEMINF and PubChem RDF | Chemical information/identifier resources | Chemical name, identifier, descriptor, and public-record links. | Identifier mapping profile. | source-profile | [CHEMINF](https://bioportal.bioontology.org/ontologies/CHEMINF), [PubChem RDF](https://pubchem.ncbi.nlm.nih.gov/docs/rdf-intro) |
| S-11 | BigSMILES | Polymer notation | `hasBigSMILES` lexical representation. | Notation/value profile. | source-profile | [BigSMILES](https://bigsmiles.readthedocs.io/) |

## Source-profile requirements

| Requirement | NanoMine/MaterialsMine | CRIPT | PolyDAT | PoLyInfo | MDS-Onto/MDO/EMMO |
| --- | --- | --- | --- | --- | --- |
| Pin source release/version | Required | Required | Required | Required | Required |
| Preserve source record ID | Required | Required | Required | Required | Required where instance data is used |
| Record transformation activity | Required | Required | Required | Required | Required |
| Class/property `skos` mapping | Required | As needed | As needed | Required | Required per selected term |
| Field/value mapping | Required | Required | Required | Required for identifiers | Optional |
| SHACL fixture | Required | Required | Required | Required | Required per implemented profile |

## Scholarly-record and publication connector rows

| ID | PolyMoDO term/property | External target | Proposed relation | Status | Guardrail | Source |
| --- | --- | --- | --- | --- | --- | --- |
| B-01 | `Data` published as a dataset | `dcat:Dataset` | `skos:closeMatch` or export dual typing | close-bridge | Use only when Data has dataset-level identity. | [DCAT](https://www.w3.org/TR/vocab-dcat-3/) |
| B-02 | `File` distributed/downloadable | `dcat:Distribution` | `skos:closeMatch` or export dual typing | close-bridge | Do not classify every File as a public distribution. | [DCAT](https://www.w3.org/TR/vocab-dcat-3/) |
| B-03 | identifier fields | `datacite:hasIdentifier`, `dcterms:identifier` | property profile | source-profile | Select by identifier type and record provenance. | [DataCite](https://sparontologies.github.io/datacite/current/datacite.html), [DCTerms](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) |
| B-04 | `Reference` | FaBiO bibliographic resource type | `skos:closeMatch` | close-bridge | Choose article, dataset, book, etc. per individual record. | [FaBiO](https://sparontologies.github.io/fabio/current/fabio.html) |
| B-05 | `Citation` relation/type | CiTO citation property/class | property-level profile | source-profile | Local Citation node remains intact. | [CiTO](https://sparontologies.github.io/cito/current/cito.html) |
| B-06 | `Author`, `Publisher`, `Journal`, `Funding` | DataCite, FaBiO, DCTerms | per-field crosswalk | source-profile | Do not collapse contributor role, person, organization, and publisher identity. | [DataCite](https://sparontologies.github.io/datacite/current/datacite.html) |