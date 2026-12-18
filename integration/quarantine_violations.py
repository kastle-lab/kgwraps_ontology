"""Separate the three PolyMat experiment result links flagged by RDFS SHACL."""
from pathlib import Path
from rdflib import Graph, Namespace
from pyshacl import validate

BASE = Path(__file__).resolve().parent
SCHEMA = BASE.parent / "schema"
P = Namespace("https://kastle-lab.org/polymodo/lod/ontology#")
EX = Namespace("http://example.org/polymat_example_data#")


def main():
    source = BASE / "results" / "combined.ttl"
    data = Graph().parse(source, format="turtle")
    ontology = Graph().parse(SCHEMA / "polymodo.owl", format="turtle")
    shapes = Graph().parse(SCHEMA / "shacl-shapes.ttl", format="turtle")
    quarantined = Graph()
    for prefix, namespace in data.namespaces():
        quarantined.bind(prefix, namespace)
    for subject in (EX.experiment39, EX.experiment40, EX.experiment530):
        for triple in list(data.triples((subject, P.hasResultProperty, None))):
            quarantined.add(triple)
            data.remove(triple)
    if len(quarantined) != 4:
        raise RuntimeError(f"Expected four result links, found {len(quarantined)}")
    reports = {}
    for mode in ("none", "rdfs"):
        conforms, report, message = validate(
            data, shacl_graph=shapes, ont_graph=ontology, inference=mode, advanced=True
        )
        if not conforms:
            raise RuntimeError(f"{mode} validation failed:\n{message}")
        reports[mode] = (report, message)
    quarantined.serialize(BASE / "results" / "combined-quarantined.ttl", format="turtle")
    data.serialize(source, format="turtle")
    for mode, (report, message) in reports.items():
        report.serialize(BASE / "results" / f"combined-{mode}-report.ttl", format="turtle")
        (BASE / "results" / f"combined-{mode}-report.txt").write_text(message)
    print(f"Retained {len(data)} triples; quarantined {len(quarantined)}. Both modes conform.")


if __name__ == "__main__":
    main()
