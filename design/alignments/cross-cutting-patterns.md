# Cross-Cutting Pattern Alignment Specification

## Scope and external releases

| Pattern | External resource | Native stance | Source |
| --- | --- | --- | --- |
| Provenance | PROV-O | Add connectors without replacing local Data, Citation, Agent, or process terms. | [PROV-O](https://www.w3.org/TR/prov-o/) |
| Observation | SOSA/SSN | Existing Observation ODP is adapted locally; expose mappings for interoperation. | [SOSA/SSN](https://www.w3.org/TR/vocab-ssn/) |
| Quantity | QUDT | Existing Quantity ODP is adapted locally; add unit/kind/value connectors incrementally. | [QUDT](https://qudt.org/doc/DOC_SCHEMA-QUDT.html) |
| Time | OWL-Time | Map explicit instant/interval/reference-system terms first. | [OWL-Time](https://www.w3.org/TR/owl-time/) |

## Provenance connector mappings

| ID | PolyMoDO term/pattern | PROV-O target | Proposed relation or pattern | Status | Guardrail |
| --- | --- | --- | --- | --- | --- |
| X-01 | `Data` | `prov:Entity` | `polymodo:Data rdfs:subClassOf prov:Entity` | proposed-subclass | Review jointly with IAO mapping; use only for information/data entities. |
| X-02 | `Process` / `Experiment` | `prov:Activity` | `polymodo:Process rdfs:subClassOf prov:Activity`; assess `Experiment` separately. | proposed-subclass | PROV activity is broad; retain native process/experiment distinction. |
| X-03 | `Agent` | `prov:Agent` | `polymodo:Agent rdfs:subClassOf prov:Agent` | proposed-subclass | Includes people, organizations, and software agents only if intended locally. |
| X-04 | `AgentRole` in activity context | `prov:Association`, `prov:Role`, `prov:qualifiedAssociation` | Activity `prov:qualifiedAssociation` Association; Association `prov:agent` Agent; Association `prov:hadRole` AgentRole. | proposed-pattern | Do not reduce this to an unqualified global Agent-to-Role relation. |
| X-05 | process uses input data | `prov:used` | `polymodo:VirtualProcess prov:used polymodo:Data` | proposed-property | Align only data inputs; material inputs need a separate BFO/OBI review. |
| X-06 | process produces output data | `prov:wasGeneratedBy` | `polymodo:Data prov:wasGeneratedBy polymodo:VirtualProcess` | proposed-property | Direction is Entity → Activity in PROV. |
| X-07 | source transformation / ingestion | `prov:wasDerivedFrom` | Result Data `prov:wasDerivedFrom` source record/data. | proposed-property | Attach source system/version and transformation activity. |

## Observation connector mappings

| ID | PolyMoDO term/pattern | SOSA/SSN target | Proposed relation or pattern | Status | Guardrail |
| --- | --- | --- | --- | --- | --- |
| X-08 | `CharacterizationProcess` | `sosa:Observation` | `skos:closeMatch`; optional dual typing in an export profile. | close-bridge | Local ODP is retained; no direct replacement hierarchy. |
| X-09 | characterization method | `sosa:Procedure` | Method instance `skos:closeMatch` or export `sosa:usedProcedure`. | proposed-pattern | A method class is not automatically a procedure individual. |
| X-10 | material/sample under characterization | `sosa:FeatureOfInterest` | Observation export uses `sosa:hasFeatureOfInterest`. | proposed-pattern | Select Material or sample only where it is the actual target of observation. |
| X-11 | property targeted/measured | `sosa:ObservableProperty`, `sosa:observedProperty` | Observation export uses `sosa:observedProperty`. | proposed-pattern | Distinguish property kind from a property assertion/value. |
| X-12 | `ResultData` | `sosa:Result`, `sosa:hasResult` | ResultData export uses `sosa:hasResult`. | proposed-pattern | Keep ResultData's native file/data semantics. |
| X-13 | `Equipment` | `sosa:Sensor` | `skos:closeMatch` only. | close-bridge | Not all equipment is a sensor; some equipment prepares or transforms samples. |

## Quantity connector mappings

| ID | PolyMoDO term/property | QUDT target | Proposed relation or pattern | Status | Guardrail |
| --- | --- | --- | --- | --- | --- |
| X-14 | `Quantity` | `qudt:QuantityValue` | `skos:closeMatch` | close-bridge | Existing Quantity ODP remains canonical. |
| X-15 | `Quantity.hasValue` | `qudt:numericValue` | `skos:closeMatch`; export numeric literals where applicable. | close-bridge | Preserve non-numeric/qualified values locally. |
| X-16 | `Quantity.hasUnit` | `qudt:unit` | `skos:closeMatch`; use QUDT unit IRIs for units in new data. | proposed-property | Do not invalidate current string units during migration. |
| X-17 | property type / measured characteristic | `qudt:quantityKind` | Export bridge when a QUDT quantity kind has been curated. | proposed-pattern | Polymer-specific property classes may have no exact quantity-kind match. |
| X-18 | uncertainty | QUDT uncertainty-related extensions | deferred | deferred | Retain native uncertainty model until a selected external representation is reviewed. |

## Time connector mappings

| ID | PolyMoDO class/property | OWL-Time target | Proposed relation | Status | Guardrail |
| --- | --- | --- | --- | --- | --- |
| X-19 | `TemporalExtent` | `time:TemporalEntity` | `rdfs:subClassOf` candidate | proposed-subclass | Accept only if the local class denotes an instant or interval. |
| X-20 | `TimeInterval` | `time:Interval` | `rdfs:subClassOf` | proposed-subclass | Stronger and preferred first temporal alignment. |
| X-21 | `PointInTime` | `time:Instant` | `rdfs:subClassOf` | proposed-subclass | Stronger and preferred first temporal alignment. |
| X-22 | `ReferenceSystem` | `time:TRS` | `skos:closeMatch` | close-bridge | Confirm that every local reference system is temporal before subclassing. |
| X-23 | process/experiment temporal extent | `time:hasTime` | export/property connector | proposed-property | Does not replace local `hasTemporalExtent`. |