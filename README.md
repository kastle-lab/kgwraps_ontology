# PolyMoDO Ontology

PolyMoDO is a modular ontology design for representing polymer-materials research. It connects research activities, processes, materials, properties, measurements, and provenance as one composed model.

## Repository contents

- [Use case](documentation/use-case.md) — domain narrative, intended datasets, and module scope.
- [Competency questions](documentation/competency_questions.md) — questions the ontology is intended to support.
- [Schema diagrams](schema_diagrams/README.md) — editable GraphML sources and PDF renderings for the six modules.
- [Key notions](design/key-notions.md) — canonical class-level inventory extracted from the schema diagrams.
- [Key-notion adaptation and alignment record](design/keynotion-adaptation-alignment.csv) — class-level pattern choices, adaptations, comparison targets, and evidence status.
- [Alignment and bridge specifications](design/alignment-and-bridge-strategy.md) — index of exact class/property candidates, cross-cutting patterns, module matrices, and source-profile mappings.

## Modules

| Module | Focus |
| --- | --- |
| Research Activity | Experiments, projects, funding, locations, inventory, and participants. |
| Process | Physical, virtual, and computational processes, including ingredients, conditions, sequencing, software, and configurations. |
| Material | Materials, matrices, fillers, particle-surface treatments, identifiers, components, and computational force fields. |
| Property | Generic, component, mechanical, viscoelastic, electrical, and dielectric properties, quantities, and uncertainty. |
| Measurement | Characterization methods, microscopy, equipment, result data, and method settings. |
| Provenance | Data, files, formats, citations, references, authors, journals, and publishers. |

## Validation

See [Validation instructions](documentation/validation.md).

Standalone OWL files for the six modules are in [schema/modules](schema/modules/README.md).

## Contributing
Contributions are welcome by the public. These guidelines help keep the ontology usable, citable, and maintainable, and support its publication as a Semantic Web resource.

### Contribution guidelines
- Open an issue before starting substantial work. Describe the use case, the proposed change, the affected module(s), and any relevant references or related resources.
- Follow the design principles and modeling decisions documented in this repository. Reuse established vocabularies and ontology design patterns where appropriate, and explain any new terms or deviations.
- Update the documentation, schema diagrams, competency questions, alignment records, and examples affected by the change.
- Validate changes before opening a pull request. Include validation results and note any known limitations or backward-compatibility impacts.
- Submit a pull request that links the relevant issue and clearly describes the change, its rationale, and its impact on existing users. Keep each pull request focused and respond to review comments.

### Availability and maintenance
- Keep the repository public and make released ontology artifacts, source files, documentation, and validation materials available under a clearly stated open license.
- Identify each release with a version and release notes. Preserve published releases and, where possible, archive them with a persistent identifier such as a DOI and provide a stable resource URL.
- Maintain human-readable documentation and machine-readable metadata, including the ontology scope, module structure, dependencies, license, version, and citation information.
- Record issues, proposed changes, deprecations, and compatibility considerations in the public issue tracker. Review contributions and update the ontology, documentation, and release artifacts as the domain evolves.

Contributions are reviewed by the maintainers and may be included in a subsequent version. These practices are intended to support the expectations for reuse, public availability, persistent citation, and a sustainability and maintenance plan.
