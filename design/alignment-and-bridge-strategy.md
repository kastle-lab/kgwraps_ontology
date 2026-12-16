# PolyMoDO Alignment and Bridge Specifications

## Specification register

| File | Scope | Primary external resources | Mapping level |
| --- | --- | --- | --- |
| [Foundation and PMDco](alignments/foundation-pmdco.md) | Foundational type, process, quality, role, device, and information-content alignment. | BFO, RO, IAO, OBI, PMDco. | Class and property candidates. |
| [Cross-cutting patterns](alignments/cross-cutting-patterns.md) | Provenance, observation, quantities, time, and workflow-plan links. | PROV-O, SOSA/SSN, QUDT, OWL-Time, P-Plan. | Pattern and property connectors. |
| [Module mapping matrix](alignments/module-mapping-matrix.md) | Explicit mappings grouped by PolyMoDO's six modules. | Foundation and cross-cutting stack. | Class/property mapping rows. |
| [Source and publication bridges](alignments/source-and-publication-bridges.md) | Source schemas, polymer/material ontologies, identifiers, and scholarly records. | NanoMine, MaterialsMine, PoLyInfo, CRIPT, PolyDAT, MDS-Onto, MDO, EMMO, DataCite, FaBiO, CiTO, DCAT, CHEMINF, PubChem, BigSMILES. | Profile, source-field, and publication connectors. |
| [Key-notion adaptation record](keynotion-adaptation-alignment.csv) | Existing per-notion source/pattern/adaptation evidence. | Dataset and pattern sources. | Evidence inventory; does not itself assert OWL mappings. |

## Global mapping rules

| Rule | Requirement |
| --- | --- |
| Subsumption | Use `rdfs:subClassOf` or `rdfs:subPropertyOf` only when every PolyMoDO instance/assertion satisfies the external definition. |
| Equivalence | Use `owl:equivalentClass` or `owl:equivalentProperty` only after separate logical review; label similarity is insufficient. |
| Matching | Use `skos:exactMatch` only for a curated interchange vocabulary; use `skos:closeMatch` by default when scope differs. |
| Existing ODPs | ODPs such as SOSA/SSN and QUDT inform existing local adaptations; mappings must not silently replace native classes/properties. |
| EMMO | Treat EMMO as a comparative bridge, not a co-foundational import beside BFO. |
