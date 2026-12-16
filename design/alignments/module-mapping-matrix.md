# PolyMoDO Module Mapping Matrix

## Mapping conventions

| Field | Meaning |
| --- | --- |
| PolyMoDO term | Current diagram label; replace with its future canonical IRI in bridge TTL. |
| Proposed external target | Exact CURIE/IRI where a stable candidate exists. |
| Relation | Intended bridge relation, not a current core axiom. |
| Status | Defined in the [strategy index](../alignment-and-bridge-strategy.md#mapping-status-vocabulary). |

## Research Activity module

| ID | PolyMoDO term/property | Proposed external target | Relation | Status | Implementation note |
| --- | --- | --- | --- | --- | --- |
| R-01 | `Experiment` | `obo:BFO_0000015` (`process`) | `rdfs:subClassOf` candidate | proposed-subclass | Assert only if Experiment denotes an occurring investigation, not an experimental record. |
| R-02 | `Experiment` | `prov:Activity` | `rdfs:subClassOf` candidate | proposed-subclass | Keep distinct from a Project and from a plan. |
| R-03 | `Project` | `prov:Entity` | `skos:closeMatch` | close-bridge | A project is not necessarily a PROV Activity. |
| R-04 | `Agent` | `prov:Agent` | `rdfs:subClassOf` | proposed-subclass | See X-03. |
| R-05 | `AgentRole`, `Experimenter` | `obo:BFO_0000023`, `prov:Role` | BFO subclass plus qualified PROV pattern | proposed-pattern | See F-14 and X-04. |
| R-06 | `Experiment.hasTemporalExtent` | `time:hasTime` | export connector | proposed-property | Retain local property. |
| R-07 | `Experiment.hasFunding` | DataCite/FRAPO funder pattern | source/publication bridge | source-profile | No exact global class/property assertion yet. |

## Process module

| ID | PolyMoDO term/property | Proposed external target | Relation | Status | Implementation note |
| --- | --- | --- | --- | --- | --- |
| P-01 | `Process` | `obo:BFO_0000015` (`process`) | `rdfs:subClassOf` | proposed-subclass | See F-03. |
| P-02 | `PhysicalProcess` | `obo:BFO_0000015` (`process`) | inherited subclass | proposed-subclass | See F-04. |
| P-03 | `ComputationalProcess` | `pmd:PMD_0000583` (`computing process`) | `rdfs:subClassOf` | proposed-subclass | See F-05. |
| P-04 | `VirtualProcess` | `pmd:PMD_0000583` (`computing process`) | `skos:closeMatch` | close-bridge | See F-06. |
| P-05 | `VirtualProcess.hasInputData` | `prov:used` | property connector | proposed-property | Map only data-input cases. |
| P-06 | `VirtualProcess.hasOutputData` | `prov:wasGeneratedBy` | inverse-direction connector | proposed-property | Output data points to generating process. |
| P-07 | `hasPrerequisiteProcess` | `p-plan:isPreceededBy` | `skos:relatedMatch` | close-bridge | Match only in plan-level export. |
| P-08 | `Ingredient.atQuantity` | QUDT quantity/value pattern | qualified-value pattern | proposed-pattern | Native Ingredient and Quantity remain local. |
| P-09 | `Condition` | PMDco process-condition/value pattern | deferred | deferred | Do not equate with BFO quality until the condition model is scoped. |
| P-10 | `Software`, `SoftwareConfiguration` | PMDco computing/device/specification patterns | deferred | deferred | Requires a deliberate distinction among executable software, configuration, and software agent. |

## Material module

| ID | PolyMoDO term/property | Proposed external target | Relation | Status | Implementation note |
| --- | --- | --- | --- | --- | --- |
| M-01 | `Material` | `obo:BFO_0000040` (`material entity`) | `rdfs:subClassOf` | proposed-subclass | See F-01. |
| M-02 | `MaterialComponent` | `obo:BFO_0000040` (`material entity`) | `rdfs:subClassOf` | proposed-subclass | See F-02. |
| M-03 | `hasComponent` | `obo:BFO_0000051` (`has part`) | `skos:closeMatch` | close-bridge | Do not promote to a BFO part relation without temporal/scoping review. |
| M-04 | material identifier properties | CHEMINF/PubChem identifier resources | identifier profile | source-profile | Link to external identifiers; do not assert identity from a label alone. |
| M-05 | `hasBigSMILES` | BigSMILES notation | lexical-value profile | source-profile | Add notation/version metadata in source profile. |
| M-06 | `ComputationForcefield` | CRIPT/PMDco computational-model vocabulary | deferred | deferred | No reviewed term-equivalence candidate. |
| M-07 | `Matrix`, `Filler`, `Additive` classes | material entity | retain local classes | deferred | Do not equate these local classes to roles until the core is refactored. |
| M-08 | matrix component participation | `pmd:PMD_0000845` (`matrix role`) | qualified-role extension | proposed-pattern | Future: material bears matrix role in a named formulation/component participation. |
| M-09 | filler component participation | `pmd:PMD_0020001` (`filler role`) | qualified-role extension | proposed-pattern | Future: material bears filler role in a named formulation/component participation. |
| M-10 | Polymer material/sample | PoLyInfo polymer substance/sample terms | curated crosswalk | source-profile | Map after identifier, sample, and polymer-structure scope is reviewed. |

## Property module

| ID | PolyMoDO term/property | Proposed external target | Relation | Status | Implementation note |
| --- | --- | --- | --- | --- | --- |
| PR-01 | `Property` | `obo:BFO_0000019` (`quality`) | `skos:closeMatch` | close-bridge | See F-10. |
| PR-02 | material-property subclasses | `pmd:PMD_0020335` (`characteristic material property`) | `skos:closeMatch` per reviewed subtype | close-bridge | Do not make a blanket equivalent-class statement. |
| PR-08 | conditional property/condition | PMDco time-qualified quality patterns | deferred | deferred | Requires local distinction between property type, assertion, quality, and condition. |

## Measurement module

| ID | PolyMoDO term/property | Proposed external target | Relation | Status | Implementation note |
| --- | --- | --- | --- | --- | --- |
| ME-01 | `CharacterizationProcess` | `obo:OBI_0000070` (`assay`) | `rdfs:subClassOf` | proposed-subclass | See F-07. |
| ME-02 | `CharacterizationProcess` | `sosa:Observation` | `skos:closeMatch` | close-bridge | Local adapted ODP remains canonical. |
| ME-03 | method classes (DSC, DMA, microscopy, spectroscopy) | MDS-Onto/NanoMine/PMDco method terms | per-method curated crosswalk | source-profile | No generic equivalence statement. |
| ME-04 | `Equipment` | `pmd:PMD_0000602` (`device`) | `rdfs:subClassOf` | proposed-subclass | See F-09. |
| ME-05 | `usesEquipment` | SOSA sensor/procedure pattern | query/export pattern | proposed-pattern | Equipment is broader than a sensor. |
| ME-06 | `ResultData` | `obo:IAO_0000109` (`measurement datum`) | `rdfs:subClassOf` | proposed-subclass | See F-13. |
| ME-07 | `ResultData` | `sosa:Result` | pattern/export bridge | proposed-pattern | Preserve local data/file associations. |

## Provenance module

| ID | PolyMoDO term/property | Proposed external target | Relation | Status | Implementation note |
| --- | --- | --- | --- | --- | --- |
| PV-01 | `Data` | `prov:Entity`, `obo:IAO_0000030` | dual candidate subclassing | proposed-subclass | Apply only to information/data entities; see F-12 and X-01. |
| PV-02 | `File` | DCAT distribution / IAO information-content entity | `skos:closeMatch` | close-bridge | A file can be an artifact or a distribution, depending on context. |
| PV-03 | `hasFile` | DCAT distribution relation | deferred | deferred | Requires decision whether Data denotes a dataset or an information artifact. |
| PV-04 | `Citation` | `cito:Citation` | `skos:closeMatch` | close-bridge | Local Citation is a provenance node; CiTO primarily represents citation relations. |
| PV-05 | `Reference` | FaBiO bibliographic resource | `skos:closeMatch` | close-bridge | Select precise FaBiO type per reference record. |
| PV-06 | DOI/author/journal/publisher fields | DataCite, DCTerms, FaBiO | property-level profile | source-profile | Map individual bibliographic fields after target vocabulary selection. |
| PV-07 | source ingestion/transformation | `prov:wasDerivedFrom`, qualified activities | provenance pattern | proposed-pattern | Retain source system, record identifier, and transformation version. |
