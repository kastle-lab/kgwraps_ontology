# Foundation and PMDco Alignment Specification

## Scope and external releases

| Field | Value |
| --- | --- |
| scope | Native Material, Process, Property, Measurement, Research Activity, and Provenance root concepts. |
| PMDco source | [PMDco release](https://raw.githubusercontent.com/materialdigital/core-ontology/main/pmdco.ttl), namespace `https://w3id.org/pmd/co/`; inspected release declares version IRI `https://w3id.org/pmd/co/3.1.1`. |
| Foundation sources | [BFO 2020](https://github.com/BFO-ontology/BFO-2020), [RO](https://obofoundry.org/ontology/ro.html), [IAO](https://obofoundry.org/ontology/iao.html), and [OBI](https://obofoundry.org/ontology/obi.html). |
| Bridge policy | Use a dedicated mappings; do not place an `owl:imports` axiom in the core ontology. |

## Class alignment rows

| ID | PolyMoDO module | PolyMoDO class | External class (exact IRI) | Proposed relation | Bridge expression after local IRIs exist | Status | Rationale / guardrail |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F-01 | Material | `Material` | `obo:BFO_0000040` (`material entity`) | `rdfs:subClassOf` | `polymodo:Material rdfs:subClassOf obo:BFO_0000040` | proposed-subclass | Confirm that computational descriptions and information artifacts are not instantiated as `Material`. |
| F-02 | Material | `MaterialComponent` | `obo:BFO_0000040` (`material entity`) | `rdfs:subClassOf` | `polymodo:MaterialComponent rdfs:subClassOf obo:BFO_0000040` | proposed-subclass | Component is treated locally as a material entity; composition/role remains contextual. |
| F-03 | Process | `Process` | `obo:BFO_0000015` (`process`) | `rdfs:subClassOf` | `polymodo:Process rdfs:subClassOf obo:BFO_0000015` | proposed-subclass | Native root for physical, virtual, and computational executions. |
| F-04 | Process | `PhysicalProcess` | `obo:BFO_0000015` (`process`) | inherited via F-03 | No additional triple required if F-03 is accepted. | proposed-subclass | Preserve local physical-process specialization. |
| F-05 | Process | `ComputationalProcess` | `pmd:PMD_0000583` (`computing process`) | `rdfs:subClassOf` | `polymodo:ComputationalProcess rdfs:subClassOf pmd:PMD_0000583` | proposed-subclass | PMDco definition covers simulation, analysis, and transformation using computational methods. |
| F-06 | Process | `VirtualProcess` | `pmd:PMD_0000583` (`computing process`) | `skos:closeMatch` | `polymodo:VirtualProcess skos:closeMatch pmd:PMD_0000583` | close-bridge | A virtual process may include data transformation beyond a computing-process execution; do not assert subclassing until scoped. |
| F-07 | Measurement | `CharacterizationProcess` | `obo:OBI_0000070` (`assay`) | `rdfs:subClassOf` | `polymodo:CharacterizationProcess rdfs:subClassOf obo:OBI_0000070` | proposed-subclass | Fits a planned process performed to determine characteristics; review against all intended characterization instances. |
| F-08 | Measurement | `CharacterizationProcess` | PMDco characterization-process taxonomy | `rdfs:subClassOf` | Deferred pending selection of the exact PMDco method superclass. | deferred | PMDco contains method-specific process terms; identify the stable common superclass before asserting. |
| F-09 | Measurement | `Equipment` | `pmd:PMD_0000602` (`device`) | `rdfs:subClassOf` | `polymodo:Equipment rdfs:subClassOf pmd:PMD_0000602` | proposed-subclass | Equipment is locally used as a device participating in process/measurement. |
| F-10 | Property | `Property` | `obo:BFO_0000019` (`quality`) | `skos:closeMatch` | `polymodo:Property skos:closeMatch obo:BFO_0000019` | close-bridge | The local class can represent property assertions/types, while BFO quality is an inhering dependent continuant. |
| F-11 | Property | material-property subtypes | `pmd:PMD_0020335` (`characteristic material property`) | `skos:closeMatch` | `polymodo:MechanicalProperty skos:closeMatch pmd:PMD_0020335` | close-bridge | Apply per subtype after checking PMDco's property distinctions; do not make one blanket equivalence. |
| F-12 | Provenance | `Data` | `obo:IAO_0000030` (`information content entity`) | `rdfs:subClassOf` | `polymodo:Data rdfs:subClassOf obo:IAO_0000030` | proposed-subclass | Use only for representational/information content, not a physical specimen. |
| F-13 | Measurement | `ResultData` | `obo:IAO_0000109` (`measurement datum`) | `rdfs:subClassOf` | `polymodo:ResultData rdfs:subClassOf obo:IAO_0000109` | proposed-subclass | Suitable where the result records a measurement output; retain generic `Data` for non-measurement artifacts. |
| F-14 | Research Activity | `AgentRole` | `obo:BFO_0000023` (`role`) | `rdfs:subClassOf` | `polymodo:AgentRole rdfs:subClassOf obo:BFO_0000023` | proposed-subclass | Keeps the native role class while grounding role semantics. |
| F-15 | Material | matrix participation | `pmd:PMD_0000845` (`matrix role`) | future qualified-role pattern | See M-08 in the module matrix. | proposed-pattern | Matrix should be contextual role participation, not an unconditional material-kind equivalence. |
| F-16 | Material | filler participation | `pmd:PMD_0020001` (`filler role`) | future qualified-role pattern | See M-09 in the module matrix. | proposed-pattern | Filler status depends on its role in a formulation. |

## Property alignment rows

| ID | PolyMoDO property | External property (exact IRI) | Proposed relation | Bridge expression after local IRIs exist | Status | Rationale / guardrail |
| --- | --- | --- | --- | --- | --- |
| F-17 | `hasComponent` | `obo:BFO_0000051` (`has part`) | `skos:closeMatch` | `polymodo:hasComponent skos:closeMatch obo:BFO_0000051` | close-bridge | Current component link may express formulation/role membership rather than time-qualified physical parthood. |
| F-18 | `hasProduct` | PMDco material-product pattern | deferred | No direct subproperty assertion. | deferred | Product requires a qualified process-output model before reusing PMDco's material-product role. |
| F-19 | `hasInputMaterial` | OBI specified-input pattern | deferred | No direct subproperty assertion. | deferred | Input material is a process relation; verify planning versus execution semantics. |
| F-20 | `hasOutputMaterial` | OBI specified-output pattern | deferred | No direct subproperty assertion. | deferred | Output material is a process relation; verify planning versus execution semantics. |
