# Use Case
## Narrative
Polymer science is a critical and rapidly evolving subfield of materials science focusing on macromolecular substances with repeating structural subunits [1]. We are supporting human researchers, materials scientists, and knowledge engineers who work in this domain [1]. The primary goals of these researchers are to navigate massive multi-dimensional search spaces, accelerate the discovery of novel materials, and streamline the reproduction of existing polymers [1]. By predicting material performance based on underlying thermodynamic variables and polymer chemistry, researchers hope to advance applications spanning from aerospace engineering to soft robotics and medical devices [1], [2].

Building a knowledge graph (KG) is important for this use case because the field is currently bottlenecked by its historical reliance on traditional, manually controlled experimentation [1]. Manual experimentation introduces subjective human error and bias and creates a severe reproducibility crisis due to the stochastic nature of polymer molecular ensembles and variations from disparate polymerization methods [1], [3]. A KG resolves this by structuring domain knowledge as semantically linked nodes and edges, forming the foundation of the Knowledge Graph-Powered Research Assistant for Polymer Science (KGWRAPS) [1]. KGWRAPS functions as an autonomous, artificially intelligent system that curates unstructured scientific literature to populate these domain-specific knowledge networks, enabling data-driven computational platforms to guide experiment design [1]. 

A KG is required over a traditional relational (tabular) database because of the profound heterogeneity and structural complexity of the underlying data. Relational databases enforce rigid, predefined schemas that struggle to capture the highly interconnected, multi-dimensional relationships between chemical components, state variables, thermodynamic properties, and synthesis procedures [1]. Furthermore, our data sources are highly disparate: we are integrating human-curated XML files from databases like NanoMine with unstructured text automatically extracted from scientific publications [1], [4]. A KG naturally maps these diverse, unstructured inputs into a cohesive, interoperable semantic framework, allowing AI agents to seamlessly reason across multimodal materials data [5].

## Inital Competency Questions
* What are the recorded ingredients, process conditions, and sequences of process nodes required to synthesize a polymer material with a specific BigSMILES identifier and target mechanical properties (e.g., tensile modulus)?
Bridges Datasets: CRIPT, NanoMine
* Which specific experimental workflows or processing methods link a defined polymer matrix to its subsequent thermal and viscoelastic characterization datafiles (e.g., DSC profiles, complex modulus traces)?
Bridges Datasets: NanoMine, CRIPT
* How do the global conditions (e.g., temperature, pressure, stirring rate) specified within a process node correlate to the final structural characteristics (e.g., molecular mass, crystallinity) of a synthesized block copolymer?
Bridges Datasets: CRIPT
* What is the relationship between the computational forcefields (e.g., CHARMM27, OPLS-AA) and building blocks assigned to a material node and the resulting properties derived from simulated computational processes?
Bridges Datasets: CRIPT
* Which characterization methods (e.g., transmission electron microscopy, dynamic light scattering) provide microstructural image datafiles for multi-component polymer nanocomposites with defined mass or volume fractions?
Bridges Datasets: NanoMine
* How do specific additives, quantities, and their order of addition during the experimental procedure influence the measured rheological properties of a composite material?
Bridges Datasets: NanoMine
* What are the constituent material components, identifiers, and exact quantity ratios linked to an experiment node representing an anionic polymerization or block copolymer synthesis?
Bridges Datasets: CRIPT
* Which data nodes contain raw molecular trajectory files (e.g., LAMMPS outputs) matching a specific set of algorithmic parameters, integration time steps, and thermodynamic ensembles?
Bridges Datasets: CRIPT
* How can researchers retrieve all citation and reference nodes linked to a specific property measurement, equipment calibration file, or computational algorithm across multiple published collections?
Bridges Datasets: CRIPT, NanoMine
* Which specific ingredients and chemical components are repeatedly utilized across independent collections to achieve target electrical conductivity values in multi-phase materials?
Bridges Datasets: NanoMine, CRIPT

## Preliminary Organization
The KGWRAPS schema is one connected ontology, organized into six visual modules for collaborative modeling. The modules do not define separate ontologies or introduce new ontology notions; shared terms and cross-module relations remain part of the composed ontology.

| Module | Current scope |
| --- | --- |
| Research Activity | Experiments, projects, funding, locations, and inventory. |
| Process | Physical, virtual, and computational processes; ingredients, conditions, sequencing, software, and software configurations. |
| Materials | Materials, matrices, fillers, particle surface treatments, identifiers, component links, and computation forcefields. |
| Properties and Quantities | Generic, component, mechanical, viscoelastic, electrical, and dielectric properties; quantities; and uncertainty. |
| Measurement | Characterization methods, microscopy, equipment, result data, and method settings. |
| Provenance | Data, files, formats, citations, references, authors, journals, and publishers. |

## Potential Datasets
* [NanoMine](https://materialsmine.org/nm/)

## Existing Resources
* [NanoMine](https://materialsmine.org/nm/)
* [CRIPT](https://www.criptapp.org/)

## References
[1] A. Saini, "A domain-knowledge ontology for knowledge graph-powered research assistant for polymer science," Master's thesis, Wright State University, 2026.

[2] R. Brighenti, Y. Li, and F. J. Vernerey, "Smart Polymers for Advanced Applications: A Mechanical Perspective Review," Frontiers in Materials, vol. 7, 2020. [Online]. Available: https://doi.org/10.3389/fmats.2020.00196

[3] M. Harris, "‘Room-temperature superconductor’ LK-99 fails replication tests," Physics World, Aug. 2023.

[4] S. Gupta, A. Mahmood, S. Shukla, and R. Ramprasad, "Bench-marking large language models for polymer property predictions," Macromolecular Rapid Communications, page e00388, 2025.

[5] S. B. Ravari, A. A. Guzman, S. Menon, S. Sandfeld, T. Hickel, and M. Stricker, "Ontology-aligned structuring and reuse of multimodal materials data and workflows toward automatic reproduction," Advanced Engineering Materials, 2026. [Online]. Available: https://doi.org/10.1002/adem.202600008
